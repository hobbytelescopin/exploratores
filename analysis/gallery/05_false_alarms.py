"""Check the 20 gallery galaxies for star spikes, starlike centres and possible afterglow.

Run after 03_gallery.py: uv run python analysis/gallery/05_false_alarms.py
The first run fetches the rest of the 40 F158 tiles. Star positions, spikes and
noise come from F158. Writes outputs/gallery/false_alarms.json and a figure.
"""
import json
import warnings
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

warnings.filterwarnings("ignore")
import astropy.units as u
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.coordinates import SkyCoord
from scipy import ndimage

from exploratores.access import find_skycell_coadds
from exploratores.artifacts import edge_overlap
from exploratores.colour import measure_sky
from exploratores.cutouts import _grid_wcs, load_tile
from exploratores.persistence import find_ghosts, ghost_mask, read_exposures
from exploratores.stars import measure_spikes, saturated_stars, spike_mask, star_flag
from exploratores.wide import FORNAX_A

CACHE = "data/cache"
table = json.load(open("outputs/gallery/table.json"))
names = [str(n) for n in find_skycell_coadds(FORNAX_A, "F158", 13 * u.arcmin)["fileSetName"]]


def prepare(name):
    tile = load_tile(name, "data", CACHE)
    return name, tile, saturated_stars(tile.pixels, load_tile(name, "context", CACHE).pixels)


with ThreadPoolExecutor(3) as pool:
    tiles = list(pool.map(prepare, names))
info = tiles[0][1].info
wcs = _grid_wcs(info, 0, 0)  # the grid that all these tiles share
stars = []
for name, tile, found in tiles:
    for s in found:
        x, y = s.x + tile.x0, s.y + tile.y0
        if all(np.hypot(x - t.x, y - t.y) > 8 for t in stars):  # tiles overlap
            stars.append(replace(s, x=x, y=y))
# The double star in 65y59 would blur the pattern (docs/false-alarms.md).
pattern = measure_spikes([(t.pixels, s) for n, t, found in tiles if "65y59" not in n for s in found])
turned = replace(pattern, angles=pattern.angles + 17)

f062 = [str(n) for n in find_skycell_coadds(FORNAX_A, "F062", 13 * u.arcmin)["fileSetName"]]
with ThreadPoolExecutor(6) as pool:
    exposures = list({e.name: e for part in pool.map(read_exposures, names + f062) for e in part}.values())
ghosts = find_ghosts(SkyCoord([wcs.pixel_to_world(s.x, s.y) for s in stars]), exposures)
print(len(stars), "saturated stars,", len(ghosts), "possible afterglow places")

fig, axes = plt.subplots(4, 5, figsize=(17, 14), layout="constrained")
result = []
for k, (r, ax) in enumerate(zip(table, axes.flat), 1):
    d = np.load(f"data/work/gallery/{r['n']:02d}_F158.npz")
    pixels, sky = d["pixels"], measure_sky(d["pixels"])
    n = pixels.shape[0]
    cx, cy = wcs.world_to_pixel(SkyCoord(r["ra"], r["dec"], unit="deg"))
    left, bottom = round(float(cx)) - n // 2, round(float(cy)) - n // 2  # as in cutout_from_tiles
    here = [replace(s, x=s.x - left, y=s.y - bottom) for s in stars]
    smooth = ndimage.gaussian_filter(np.nan_to_num(pixels - sky.level), 3)
    # The same outline as 03_gallery.py.
    level = 3 * max(1.4826 * np.median(np.abs(smooth[smooth < np.median(smooth)] - np.median(smooth))), 1e-4)
    label, _ = ndimage.label(smooth > level)
    galaxy = label == label[n // 2, n // 2]
    # Smoothing makes fainter spikes visible, so ask for spikes above a third of the noise.
    spikes, control = (spike_mask(pixels.shape, here, p, sky.noise / 3) for p in (pattern, turned))
    glow = ghost_mask(pixels.shape, ghosts, _grid_wcs(info, left, bottom))
    on, chance = edge_overlap(galaxy, spikes)
    row = dict(k=k, n=r["n"], star=star_flag(pixels, n // 2, n // 2, here, pattern), spikes_on=on, spikes_frame=chance,
               spikes_on_turned=float(control[galaxy].mean()), spikes_beside=float(np.median(smooth[spikes & ~galaxy]) / sky.noise) if (spikes & ~galaxy).any() else None,
               glow_on=float(glow[galaxy].mean()), glow_frame=float(glow.mean()))
    result.append(row)
    print(row, flush=True)
    ax.imshow(np.arcsinh(smooth / sky.noise), origin="lower", cmap="cividis", vmin=-0.3, vmax=2.5)
    ax.contour(spikes, [0.5], colors="white", linewidths=1)
    if glow.any():
        ax.contour(glow, [0.5], colors="white", linewidths=1.5, linestyles="dotted")
    ax.set_title(f"{k}  spikes {on:.0%}  glow {row['glow_on']:.0%}")
    ax.axis("off")
fig.savefig("outputs/gallery/false_alarms.png", dpi=75)
json.dump(result, open("outputs/gallery/false_alarms.json", "w"), indent=1)
