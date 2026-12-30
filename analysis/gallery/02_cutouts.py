"""Cut the chosen galaxies out in three filters and measure what could mislead us.

Run after 01_shortlist.py: uv run python analysis/gallery/02_cutouts.py
Streams about 8 GB the first time (kept in data/cache). Writes data/work/gallery/.
"""
import json
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

warnings.filterwarnings("ignore")
import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord

from exploratores.access import find_skycell_coadds
from exploratores.cutouts import load_tile, make_cutout

# Picked by eye from the 60 brightest objects, for variety. Not a fair sample of anything.
# These are places in shortlist.json, so they only hold for the 2026-12-05 catalogs.
PICKS = [9, 10, 11, 13, 14, 16, 22, 23, 24, 26, 31, 33, 35, 37, 39, 46, 47, 49, 52, 54]
FILTERS = ("F062", "F158", "F213")
OUT = Path("data/work/gallery")
OUT.mkdir(parents=True, exist_ok=True)
rows = json.load(open("data/work/shortlist.json"))


def place(i):
    r = rows[i]
    return SkyCoord(r["ra"], r["dec"], unit="deg"), max(14.0, r["extent"] * 1.6) * u.arcsec


def names(job):
    where, size = place(job[0])
    return [str(n) for n in find_skycell_coadds(where, job[1], size / np.sqrt(2) + 1 * u.arcsec)["fileSetName"]]


jobs = [(i, f) for i in PICKS for f in FILTERS]
with ThreadPoolExecutor(6) as pool:
    tiles = sorted({n for found in pool.map(names, jobs) for n in found})
    print(len(tiles), "mosaics", flush=True)
    # Fetch first, once each, so two galaxies in one tile don't download it twice.
    def fetch(job):
        load_tile(*job, "data/cache")
    list(pool.map(fetch, [(n, a) for n in tiles for a in ("data", "context")]))


def cut(job):
    i, f = job
    where, size = place(i)
    c = make_cutout(where, f, size, cache_dir="data/cache")
    np.savez(OUT / f"{i:02d}_{f}.npz", pixels=c.pixels, edges=c.edges, flags=np.array(c.flags, dtype=str),
             tiles=np.array(c.tiles), seam=max((abs(s.step) for s in c.seams), default=0.0))
    return i, f, c.pixels.shape[0], c.flags


with ThreadPoolExecutor(3) as pool:
    for done in pool.map(cut, jobs):
        print(*done, flush=True)
