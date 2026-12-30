"""Test the star, spike and persistence checks on the 40 F158 tiles around Fornax A.

Run: uv run python analysis/false_alarms/01_measure.py
The first run fetches about 5 GB of mosaics and catalogs into data/cache; after
that it takes about a minute. Prints every number quoted in docs/false-alarms.md
and saves what 02_figures.py needs in data/work/false_alarms.pkl.
"""
import pickle
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

warnings.filterwarnings("ignore")
import astropy.units as u
import numpy as np
import pyarrow.parquet as pq
import requests
from astropy.coordinates import SkyCoord

from exploratores.access import find_skycell_coadds
from exploratores.cutouts import _grid_wcs, load_tile
from exploratores.persistence import Exposure, find_ghosts, read_exposures
from exploratores.stars import STAR_SPIKES, count_spikes, measure_spikes, saturated_stars, spike_mask
from exploratores.wide import FORNAX_A

CACHE = Path("data/cache")
COLUMNS = ["x_centroid", "y_centroid", "ra_centroid", "dec_centroid", "kron_abmag", "ellipticity",
           "is_extended", "fluxfrac_radius_50"]


def catalog(name):
    path = CACHE / "cat" / f"{name}_cat.parquet"
    path.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(4):
        if path.exists():
            break
        r = requests.get("https://mast.stsci.edu/search/roman/api/v0.1/retrieve_product",
                         params={"product_name": path.name})
        if r.ok and r.content[:4] == b"PAR1":
            path.write_bytes(r.content)
        else:
            time.sleep(3)
    table = pq.read_table(path, columns=COLUMNS)
    return {c: np.nan_to_num(table[c].to_numpy().astype(float), nan=-99) for c in COLUMNS}


def prepare(name):
    tile = load_tile(name, "data", CACHE)
    stars = saturated_stars(tile.pixels, load_tile(name, "context", CACHE).pixels)
    return name, tile, _grid_wcs(tile.info, tile.x0, tile.y0), catalog(name), stars


names = [str(n) for n in find_skycell_coadds(FORNAX_A, "F158", 13 * u.arcmin)["fileSetName"]]
with ThreadPoolExecutor(3) as pool:
    tiles = list(pool.map(prepare, names))

# --- 1. Saturated stars. Tiles overlap, so the same star can be found twice.
grid, sky_places = [], []
for name, tile, wcs, _, stars in tiles:
    for s in stars:
        x, y = s.x + tile.x0, s.y + tile.y0
        if all(np.hypot(x - t.x, y - t.y) > 8 for t in grid):
            grid.append(replace(s, x=x, y=y))
            sky_places.append([float(v) for v in wcs.pixel_to_world_values(s.x, s.y)])
print(f"1. saturated stars: {len(grid)} in {len(tiles)} tiles")

# --- 2. Spikes: measure the pattern, then test it on objects that played no part in that.
# The saturated double star in 65y59 would blur the pattern.
pairs = [(tile.pixels, s) for name, tile, _, _, stars in tiles if "65y59" not in name for s in stars]
pattern = measure_spikes(pairs)
print(f"2. spikes from {pattern.n_stars} stars: angles {np.round(pattern.angles, 1)}, width {pattern.width} deg")
halves = [measure_spikes(pairs[i::2]).angles for i in (0, 1)]
print("   largest angle difference between two halves of the stars:", round(float(np.abs(halves[0] - halves[1]).max()), 2))

rows = []
for name, tile, _, cat, stars in tiles:
    inside = (cat["kron_abmag"] > 0) & (cat["kron_abmag"] < 19)
    for c in "xy":
        inside &= (cat[f"{c}_centroid"] > 100) & (cat[f"{c}_centroid"] < 4900)
    dx = (cat["ra_centroid"] - 50.67412) * np.cos(np.radians(37.2)) * 60
    dy = (cat["dec_centroid"] + 37.2082) * 60
    inside &= (np.hypot(dx, dy) > 4) & (np.hypot(dx - 0.5, dy - 6.27) > 1.8)  # off the two big galaxies
    for i in np.flatnonzero(inside):
        x, y = cat["x_centroid"][i], cat["y_centroid"][i]
        if any(np.hypot(s.x - x, s.y - y) < 15 for s in stars):
            continue  # already caught as saturated
        rows.append([cat["kron_abmag"][i], cat["fluxfrac_radius_50"][i], cat["ra_centroid"][i], cat["dec_centroid"][i],
                     count_spikes(tile.pixels, x, y, pattern), count_spikes(tile.pixels, x, y, pattern, rotate=17)])
rows = np.array(rows)
for low, high in ((14, 16), (16, 17), (17, 18), (18, 19)):
    for label, kind in (("compact (r50 < 0.16\")", rows[:, 1] < 0.16), ("extended (r50 > 0.4\")", rows[:, 1] > 0.4)):
        r = rows[kind & (rows[:, 0] >= low) & (rows[:, 0] < high)]
        print(f"   mag {low}-{high} {label}: {(r[:, 4] >= STAR_SPIKES).sum()} of {len(r)} called stars; "
              f"{(r[:, 5] >= STAR_SPIKES).sum()} with the pattern turned 17 deg")
for r in rows[(rows[:, 1] > 0.4) & (rows[:, 4] >= STAR_SPIKES)]:
    print("   extended but called a star: mag %.1f r50 %.2f RA %.5f Dec %.5f spikes %d" % tuple(r[:5]))

# --- 3. Catalog entries lying on spikes, against the same mask turned by 17 degrees.
turned = replace(pattern, angles=pattern.angles + 17)
found = np.zeros((2, 3))
for name, tile, _, cat, _ in tiles:
    near = [replace(s, x=s.x - tile.x0, y=s.y - tile.y0) for s in grid]
    sample = tile.pixels[::7, ::7]
    noise = 1.4826 * np.nanmedian(np.abs(sample - np.nanmedian(sample)))
    a, b = (spike_mask(tile.pixels.shape, near, p, noise) for p in (pattern, turned))
    x, y = (np.clip(np.round(cat[f"{c}_centroid"]), 0, 4999).astype(int) for c in "xy")
    thin = (cat["ellipticity"] > 0.6) & (cat["is_extended"] > 0) & (cat["kron_abmag"] > 0) & (cat["kron_abmag"] < 27)
    for k, mask in enumerate((a & ~b, b & ~a)):  # leaves out the discs around the stars
        found[k] += mask.sum(), mask[y, x].sum(), (mask[y, x] & thin).sum()
print("3. on spikes / on the turned mask: pixels %d / %d, all entries %d / %d, thin extended entries %d / %d"
      % tuple(found.T.ravel()))

# --- 4. Persistence. The control runs time backwards: places a star was about to visit.
f062 = [str(n) for n in find_skycell_coadds(FORNAX_A, "F062", 13 * u.arcmin)["fileSetName"]]
with ThreadPoolExecutor(6) as pool:  # F062 was taken just before F158, so its stars count too
    exposures = list({e.name: e for part in pool.map(read_exposures, names + f062) for e in part}.values())
backwards = [Exposure(e.name, e.detector, -e.end, -e.start, e.corners) for e in exposures]
stars = SkyCoord(sky_places, unit="deg")
apart = lambda g, h: np.hypot((g.ra - h.ra) * np.cos(np.radians(37.2)), g.dec - h.dec) * 3600  # noqa: E731


def places(source):
    """Separate places seen in F158, each with its shortest delay."""
    kept = []
    for g in sorted(find_ghosts(stars, source, max_delay=50 * u.min), key=lambda g: g.delay):
        if "_f158_" in g.seen_in and all(apart(g, h) > 1.5 for h in kept):
            kept.append(g)
    return kept


yy, xx = np.mgrid[-20:21, -20:21]
R = np.hypot(yy, xx)


def look(ghosts):
    out = []
    for g in ghosts:
        for _, tile, wcs, _, _ in tiles:
            x, y = (int(round(float(v))) for v in wcs.world_to_pixel_values(g.ra, g.dec))
            if 20 <= x < 4980 and 20 <= y < 4980:
                q = tile.pixels[y - 20 : y + 21, x - 20 : x + 21]
                if np.isfinite(q).all() and np.std(q[R > 14]) < 0.03:  # skip places next to bright objects
                    out.append((g, q - np.median(q[R > 14])))
                break
    return out


forward = places(exposures)
control = [g for g in places(backwards) if all(apart(g, h) > 3 for h in forward)]
groups = {"under 3 min": [g for g in forward if g.delay < 180], "12 to 18 min": [g for g in forward if 720 < g.delay < 1080],
          "18 to 50 min": [g for g in forward if g.delay > 1080], "control": control}
print(f"4. {len(exposures)} exposures")
stacks = {}
for label, ghosts in groups.items():
    stacks[label] = look(ghosts)
    v = np.array([np.median(q[R < 5]) for _, q in stacks[label]])
    error = 1.2533 * 1.4826 * np.median(np.abs(v - np.median(v))) / np.sqrt(len(v))
    print(f"   {label}: {len(v)} places, middle brightness {np.median(v):.5f} +- {error:.5f} MJy/sr")
per_star = {}
for g, q in stacks["under 3 min"]:
    per_star.setdefault(g.star, []).append(np.median(q[R < 5]))
level = np.median([np.median(q[R < 5]) for _, q in stacks["under 3 min"]])
print(f"   stars with a positive smudge: {sum(np.median(v) > 0 for v in per_star.values())} of {len(per_star)}")
print(f"   middle smudge: {-2.5 * np.log10(level * 1e6 * np.radians(1 / 3600) ** 2 / 3631):.1f} AB mag per square arcsec")

Path("data/work").mkdir(parents=True, exist_ok=True)
pickle.dump({"pattern": pattern, "stacks": stacks, "grid": grid, "sky": sky_places, "names": names}, open("data/work/false_alarms.pkl", "wb"))
