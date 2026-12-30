"""Apply the bright-star check to the 60 brightest shortlist objects and compare with labels by eye.

Run after 01_shortlist.py: uv run python analysis/gallery/01b_star_check.py
"""
import glob
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from astropy.coordinates import SkyCoord

from exploratores.artifacts import looks_like_bright_star
from exploratores.cutouts import _grid_wcs, load_tile

STARS_BY_EYE = {0, 1, 2, 3, 4, 5, 6, 7, 8, 18}  # places in shortlist.json
rows = json.load(open("data/work/shortlist.json"))[:60]
names = {p.split("_")[-3]: p.split("/")[-1][:-12] for p in glob.glob("data/cache/cat/*_f158_cat.parquet")}


def check(tile):
    t = load_tile(names[tile], "data", "data/cache")
    wcs, found = _grid_wcs(t.info, t.x0, t.y0), {}
    for i, r in enumerate(rows):
        if r["tile"] == tile:
            x, y = (int(v) for v in wcs.world_to_pixel(SkyCoord(r["ra"], r["dec"], unit="deg")))
            stamp = t.pixels[max(0, y - 36) : y + 37, max(0, x - 36) : x + 37]
            found[i] = looks_like_bright_star(stamp), float(np.nanmax(stamp))
    return found


result = {}
with ThreadPoolExecutor(3) as pool:
    for part in pool.map(check, sorted({r["tile"] for r in rows})):
        result.update(part)
called = {i for i, (star, _) in result.items() if star}
print("called stars:", sorted(called))
print("missed:", sorted(STARS_BY_EYE - called), "wrongly called:", sorted(called - STARS_BY_EYE))
print("highest galaxy peak", max(p for i, (_, p) in result.items() if i not in STARS_BY_EYE),
      "lowest star peak", min(p for i, (_, p) in result.items() if i in STARS_BY_EYE))
