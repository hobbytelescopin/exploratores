"""Visibility and clutter for the 40 standouts, against the owner's picks. Plan: README.md.

Run from outputs/standouts/ after final.py and page.py: uv run python ../../analysis/taste/measure.py
"""
import json
import pickle

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from exploratores.colour import measure_sky

PICKS = "O1 O3 O6 O9 R2 R3 R4 R5".split()
GRID = 100


def frame(stamp, dx, dy, width):
    """The shown frame on a GRID x GRID grid, by averaging pixels."""
    n = int(width / 0.055)
    edges = np.linspace(-n / 2, n / 2, GRID + 1)
    iy, ix = np.mgrid[: stamp.shape[0], : stamp.shape[1]]
    c = stamp.shape[0] // 2
    ok = np.isfinite(stamp)
    total, *_ = np.histogram2d((iy - c - dy)[ok], (ix - c - dx)[ok], [edges, edges], weights=stamp[ok])
    count, *_ = np.histogram2d((iy - c - dy)[ok], (ix - c - dx)[ok], [edges, edges])
    return np.where(count > 0, total / np.maximum(count, 1), np.nan)


def measure(stamp, dx, dy, width):
    grid = frame(stamp, dx, dy, width) - measure_sky(stamp).level
    step = grid[:, 1:] - grid[:, :-1]
    noise = 1.4826 * np.nanmedian(np.abs(step)) / np.sqrt(2)
    lit = np.nan_to_num(grid) > 5 * noise
    label, n = ndimage.label(lit)
    yy, xx = np.mgrid[:GRID, :GRID] - (GRID - 1) / 2
    middle = np.exp(-(xx**2 + yy**2) / (2 * (GRID / 5) ** 2))
    weight = ndimage.sum(np.nan_to_num(grid) * middle, label, range(1, n + 1))
    subject = label == 1 + int(np.argmax(weight))
    outside = ~subject & np.isfinite(grid)
    return dict(visibility=float(np.median(grid[subject]) / noise), clutter=float(lit[outside].mean()),
                size=float(subject.mean()), light=float(grid[subject].sum() / grid[lit].sum())), subject, lit


def auc(score, picked):
    a, b = score[picked], score[~picked]
    return float((a[:, None] > b).mean() + 0.5 * (a[:, None] == b).mean())


def test(score, picked, rng, tries=20000):
    real = auc(score, picked)
    fake = [auc(score, rng.permutation(picked)) for _ in range(tries)]
    return real, float((np.sum(np.array(fake) >= real) + 1) / (tries + 1))


if __name__ == "__main__":
    stamps = {}
    for p in (1049, 1060, 1061, 1062):
        stamps.update(pickle.load(open(f"final_{p}.pkl", "rb")))
    keys = json.load(open("keys.json"))  # page id -> stamp key and offset in pixels
    out, tiles = {}, []
    for i, (k, dx, dy, w) in keys.items():
        out[i], subject, lit = measure(stamps[k]["f158"][0].astype(float), dx, dy, w)
        pic = np.asarray(Image.open(f"page/{i}-standard.jpg").resize((200, 200))).copy()
        big = np.kron(subject[::-1], np.ones((2, 2), bool))
        rim = big ^ ndimage.binary_erosion(big, iterations=2)
        pic[rim] = (255, 255, 0)
        im = Image.fromarray(pic)
        ImageDraw.Draw(im).text((4, 4), f"{i} v{out[i]['visibility']:.0f} c{out[i]['clutter']:.2f}", fill="white")
        tiles.append(im)
    sheet = Image.new("RGB", (8 * 200, 5 * 200))
    for n, im in enumerate(tiles):
        sheet.paste(im, (n % 8 * 200, n // 8 * 200))
    sheet.save("taste_overlay.png")
    json.dump(out, open("taste.json", "w"), indent=1)
