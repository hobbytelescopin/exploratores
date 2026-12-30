"""Draw the colour pictures and work out, per galaxy, what could mislead us.

Run after 02_cutouts.py: uv run python analysis/gallery/03_gallery.py
Writes outputs/gallery/<n>_{standard,blueyellow}.jpg and outputs/gallery/table.json.
"""
import glob
import json
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import matplotlib.image as mpimg
import numpy as np
import pyarrow.parquet as pq
from scipy import ndimage

from exploratores.artifacts import edge_overlap
from exploratores.colour import colour_pair, measure_sky

FILTERS = ("F062", "F158", "F213")
SCALE = 0.055
rows = json.load(open("data/work/shortlist.json"))
out = Path("outputs/gallery")
out.mkdir(parents=True, exist_ok=True)
data = {}
for path in sorted(glob.glob("data/work/gallery/*_F158.npz")):
    i = int(Path(path).name[:2])
    data[i] = {f: dict(np.load(f"data/work/gallery/{i:02d}_{f}.npz")) for f in FILTERS}

# Bright stars anywhere in the field, to warn about spikes and glare.
stars = []
for path in glob.glob("data/cache/cat/*_f158_cat.parquet"):
    t = pq.read_table(path, columns=["ra_centroid", "dec_centroid", "is_extended", "kron_abmag"])
    k = ~t["is_extended"].to_numpy().astype(bool) & (t["kron_abmag"].to_numpy() < 17)
    stars.append(np.c_[t["ra_centroid"].to_numpy()[k], t["dec_centroid"].to_numpy()[k], t["kron_abmag"].to_numpy()[k]])
stars = np.concatenate(stars)
bright = np.array([[r["ra"], r["dec"]] for i, r in enumerate(rows[:60]) if i in {0, 1, 2, 3, 4, 5, 6, 7, 8, 18}])

table = []
for i, d in data.items():
    r, sub, sky = rows[i], {}, {}
    for f in FILTERS:
        sky[f] = measure_sky(d[f]["pixels"])
        sub[f] = d[f]["pixels"] - sky[f].level
    smooth = ndimage.gaussian_filter(np.nan_to_num(sub["F158"]), 3)
    # Galaxy outline: the connected patch at the centre brighter than 3 times the smoothed noise.
    level = 3 * max(1.4826 * np.median(np.abs(smooth[smooth < np.median(smooth)] - np.median(smooth))), 1e-4)
    label, _ = ndimage.label(smooth > level)
    c = label.shape[0] // 2
    mask = label == label[c, c] if label[c, c] else np.zeros_like(label, bool)
    row = dict(n=i, ra=r["ra"], dec=r["dec"], width=label.shape[0] * SCALE, pieces=r["pieces"],
               area_share=float(mask.mean()))
    row["on_edges"], row["edges_chance"] = edge_overlap(mask, d["F158"]["edges"]) if mask.any() else (np.nan, np.nan)
    rim = mask & ~ndimage.binary_erosion(mask, iterations=6)
    for f in FILTERS:
        outer = float(np.nanmedian(sub[f][rim]))
        row[f] = dict(sky=sky[f].level, noise=sky[f].noise, slope=sky[f].slope, rim=outer,
                      slope_vs_rim=sky[f].slope / outer if outer > 0 else None,
                      seam=float(d[f]["seam"]), n_tiles=len(d[f]["tiles"]),
                      negative=int((d[f]["pixels"] < 0).sum()), missing=int(np.isnan(d[f]["pixels"]).sum()))
    flux = {f: float(np.nansum(sub[f][mask])) for f in FILTERS}
    row["F062-F158"] = float(-2.5 * np.log10(flux["F062"] / flux["F158"]))
    row["F158-F213"] = float(-2.5 * np.log10(flux["F158"] / flux["F213"]))
    near = np.r_[stars[:, :2], bright]
    row["star_dist"] = float(np.hypot((near[:, 0] - r["ra"]) * np.cos(np.radians(r["dec"])), near[:, 1] - r["dec"]).min() * 3600)
    row["_flux"], row["_sub"] = flux, sub
    table.append(row)

# One set of filter weights for all galaxies, so their colours can be compared: the typical galaxy is grey.
weight = {f: float(np.median([r["_flux"]["F158"] / r["_flux"][f] for r in table])) for f in FILTERS}
print("weights", weight)
for r in table:
    s = [r["_sub"][f] * weight[f] for f in ("F213", "F158", "F062")]
    noise = np.sqrt(sum((weight[f] * r[f]["noise"]) ** 2 for f in FILTERS)) / 3
    middle = np.nanmean(s, axis=0)
    top = np.nanpercentile(middle, 99.8)
    for name, rgb in zip(("standard", "blueyellow"), colour_pair(*s, faint=4 * noise, bright=max(top, 40 * noise), exaggerate=1.2)):
        k = max(1, round(700 / rgb.shape[0]))  # enlarge small ones by whole pixels
        mpimg.imsave(out / f"{r['n']:02d}_{name}.png", np.kron(rgb, np.ones((k, k, 1))), origin="lower")
    print(f"{r['n']:2d} w {r['width']:4.0f}\" edges {r['on_edges']:.2f}/{r['edges_chance']:.2f} star {r['star_dist']:5.1f}\" "
          f"col {r['F062-F158']:.2f} {r['F158-F213']:.2f} area {r['area_share']:.2f} | "
          + " | ".join(f"{f} slope/rim {r[f]['slope_vs_rim'] or -1:.2f} neg {r[f]['negative']} nan {r[f]['missing']} tiles {r[f]['n_tiles']} seam {r[f]['seam']:.4f}" for f in FILTERS))
json.dump([{k: v for k, v in r.items() if k[0] != "_"} for r in table], open(out / "table.json", "w"), indent=1)
