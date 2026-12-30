"""Three pictures of what the checks catch. Run after 01_measure.py; writes outputs/false_alarms/."""
import pickle
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyarrow.parquet as pq
from scipy.ndimage import gaussian_filter

from exploratores.cutouts import load_tile
from exploratores.stars import exposure_count, saturated_stars, spike_mask

plt.rcParams.update({"font.size": 15, "axes.titlesize": 16})
OUT = Path("outputs/false_alarms")
OUT.mkdir(parents=True, exist_ok=True)
saved = pickle.load(open("data/work/false_alarms.pkl", "rb"))
name = next(n for n in saved["names"] if "61y60" in n)
pixels, context = (load_tile(name, k, "data/cache").pixels for k in ("data", "context"))
stars = saturated_stars(pixels, context)
x, y = round(stars[0].x), round(stars[0].y)
sky = np.nanmedian(pixels[::7, ::7])
noise = 1.4826 * np.nanmedian(np.abs(pixels[::7, ::7] - sky))


def panels(n, width, height):
    figure, axes = plt.subplots(1, n, figsize=(width, height), layout="constrained")
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
    return figure, axes


h = 20
box = np.s_[y - h : y + h + 1, x - h : x + h + 1]
fig, ax = panels(2, 14, 7)
ax[0].set_facecolor("white")
ax[0].imshow(np.log10(np.clip(pixels[box], 1, None)), origin="lower", cmap="cividis")
ax[0].set_title("Core of a saturated star (white: no data)")
image = ax[1].imshow(exposure_count(context)[box], origin="lower", cmap="cividis")
ax[1].set_title("Exposures that reached each pixel")
fig.colorbar(image, ax=ax[1], shrink=0.8)
fig.savefig(OUT / "1_saturated_star.png", dpi=110)

h = 500
cat = pq.read_table(f"data/cache/cat/{name}_cat.parquet")
col = {c: np.nan_to_num(cat[c].to_numpy().astype(float), nan=-99)
       for c in ("x_centroid", "y_centroid", "kron_abmag", "ellipticity", "is_extended")}
cx, cy = col["x_centroid"], col["y_centroid"]
mask = spike_mask(pixels.shape, stars, saved["pattern"], noise)
hit = (mask[np.clip(cy.round(), 0, 4999).astype(int), np.clip(cx.round(), 0, 4999).astype(int)]
       & (col["ellipticity"] > 0.6) & (col["is_extended"] > 0) & (col["kron_abmag"] > 0) & (col["kron_abmag"] < 27)
       & (abs(cx - x) < h) & (abs(cy - y) < h) & (np.hypot(cx - x, cy - y) > 40))
fig, ax = panels(2, 18, 9.8)
for a in ax:
    a.imshow(np.arcsinh((pixels[y - h : y + h, x - h : x + h] - sky) / 0.01), origin="lower", cmap="cividis", vmin=-1, vmax=7)
ax[0].set_title("A bright star near Fornax A (F158)")
ax[1].scatter(cx[hit] - x + h, cy[hit] - y + h, s=330, facecolors="none", edgecolors="white", linewidths=2)
ax[1].set_title(f"The {hit.sum()} catalog entries our check flags here")
fig.savefig(OUT / "2_star_spikes.png", dpi=100)
print("flagged around this star:", hit.sum())

after, control = saved["stacks"]["under 3 min"], saved["stacks"]["control"]
# The clearest single case: brightest smudge among the places with a quiet surrounding.
yy, xx = np.mgrid[-20:21, -20:21]
R = np.hypot(yy, xx)
ghost, stamp = max((s for s in after if np.std(s[1][R > 14]) < 0.012), key=lambda s: np.median(s[1][R < 5]))
fig, ax = panels(3, 19, 7.8)
ax[0].imshow(gaussian_filter(stamp, 1), origin="lower", cmap="cividis", vmin=-0.005, vmax=0.025)
ax[0].set_title(f"The clearest smudge, {ghost.delay:.0f} s after\na star left these pixels (smoothed)")
for a, group, title in ((ax[1], after, "Median of {} places\na star had just left"), (ax[2], control, "Control: median of {} places\na star was about to reach")):
    a.imshow(np.median([q for _, q in group], axis=0), origin="lower", cmap="cividis", vmin=-0.003, vmax=0.008)
    a.set_title(title.format(len(group)))
fig.savefig(OUT / "3_afterglow.png", dpi=100)
print("clearest smudge at", ghost)
