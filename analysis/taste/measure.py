"""Visibility and clutter for the 40 standouts, against the owner's picks. Plan: README.md.

Run from outputs/standouts/ after final.py and page.py: uv run python ../../analysis/taste/measure.py
"""
import heapq
import json
import pickle

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from exploratores.colour import measure_sky

PICKS = "M3 O1 O3 O6 O9 R2 R3 R4 R5".split()
GRID = 100
# Hand-placed marks, added after the overlay showed the code had taken the wrong subject or merged
# a neighbour into it, and before any comparison with the picks. (x, y) on a 200 x 200 picture, y
# down: first the subject, then neighbours to cut away.
MARKS = {
    "O1": [(124, 40), (190, 60)], "O4": [(78, 90), (60, 20), (102, 130), (170, 180)], "O6": [(140, 112)],
    "R3": [(130, 130), (15, 155), (70, 35)], "G3": [(105, 125)], "L7": [(100, 100), (60, 20), (18, 68)],
    "R4": [(76, 105), (190, 190)], "M6": [(50, 100), (100, 180), (70, 180)], "M10": [(110, 65), (70, 5)],
    "L2": [(70, 75), (80, 5)], "L6": [(97, 97), (180, 92)], "O9": [(115, 100), (45, 105)],
    "O7": [(110, 112), (157, 90), (70, 190)], "M3": [(80, 70), (70, 183)],
}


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


def flood(image, spots):
    """Split touching objects: grow each mark outwards, always taking the brightest cell next."""
    owner = np.zeros(image.shape, int)
    queue = [(-np.inf, spot, j) for j, spot in enumerate(spots, 1)]
    heapq.heapify(queue)
    while queue:
        _, (y, x), j = heapq.heappop(queue)
        if owner[y, x]:
            continue
        owner[y, x] = j
        for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= v < image.shape[0] and 0 <= u < image.shape[1]:
                if not owner[v, u] and np.isfinite(image[v, u]):
                    heapq.heappush(queue, (-image[v, u], (v, u), j))
    return owner


def measure(stamp, dx, dy, width, marks=()):
    grid = frame(stamp, dx, dy, width) - measure_sky(stamp).level
    step = grid[:, 1:] - grid[:, :-1]
    noise = 1.4826 * np.nanmedian(np.abs(step)) / np.sqrt(2)
    lit = np.nan_to_num(grid) > 5 * noise
    label, n = ndimage.label(lit)
    yy, xx = np.mgrid[:GRID, :GRID] - (GRID - 1) / 2
    middle = np.exp(-(xx**2 + yy**2) / (2 * (GRID / 5) ** 2))
    weight = ndimage.sum(np.nan_to_num(grid) * middle, label, range(1, n + 1))
    subject = label == 1 + int(np.argmax(weight))
    if marks:
        spots = [(min(GRID - 1, int((200 - y) / 2)), min(GRID - 1, int(x / 2))) for x, y in marks]
        if lit[spots[0]]:
            blob = label == label[spots[0]]
            smooth = ndimage.gaussian_filter(np.nan_to_num(grid), 1)
            subject = flood(np.where(blob, smooth, -np.inf), spots) == 1
        else:  # too faint to be found: use a disc of 10 cells
            subject = (yy + (GRID - 1) / 2 - spots[0][0]) ** 2 + (xx + (GRID - 1) / 2 - spots[0][1]) ** 2 < 100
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
        out[i], subject, lit = measure(stamps[k]["f158"][0].astype(float), dx, dy, w, MARKS.get(i, ()))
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
