"""Shortlist gallery galaxies: join catalog pieces of one galaxy, and flag possible stars.

Run: uv run python analysis/gallery/01_shortlist.py   (needs the catalogs that
analysis/fornax_a/05_first_galaxy_selection.py puts in data/cache/cat)

Pieces: extended catalog entries whose outlines (bounding boxes) touch, give or
take PAD pixels, count as one object. Real close pairs are joined too, which is
fine for a gallery: they belong in the same picture.
"""
import glob
import json

import numpy as np
import pyarrow.parquet as pq
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

SCALE = 0.055  # arcsec per pixel
PAD = 5        # pixels
RA0, DEC0 = 50.67412, -37.20820  # NGC 1316
COLS = ["ra_centroid", "dec_centroid", "x_centroid", "y_centroid", "bbox_xmin", "bbox_xmax", "bbox_ymin",
        "bbox_ymax", "segment_area", "ellipticity", "fluxfrac_radius_50", "is_extended", "kron_abmag",
        "segment_flux", "psf_flux", "warning_flags", "image_flags"]

parts = []
for t, path in enumerate(sorted(glob.glob("data/cache/cat/*_f158_cat.parquet"))):
    table = pq.read_table(path, columns=COLS)
    d = {c: table[c].to_numpy() for c in COLS}
    keep = np.isfinite(d["kron_abmag"]) & (d["segment_area"] > 0.3)
    for c in "xy":  # tiles overlap by 200 pixels, so this also removes repeats
        keep &= (d[f"{c}_centroid"] > 100) & (d[f"{c}_centroid"] < 4900)
    parts.append({**{c: v[keep] for c, v in d.items()}, "tile": np.full(keep.sum(), path.split("_")[-3])})
d = {c: np.concatenate([p[c] for p in parts]) for c in (*COLS, "tile")}
ext = d["is_extended"].astype(bool)
# Flat-sky offsets in arcsec, x growing to the west like the pixels do.
x = -(d["ra_centroid"] - RA0) * np.cos(np.radians(DEC0)) * 3600
y = (d["dec_centroid"] - DEC0) * 3600
hw = (d["bbox_xmax"] - d["bbox_xmin"]) / 2 * SCALE
hh = (d["bbox_ymax"] - d["bbox_ymin"]) / 2 * SCALE

# The first rule (05_first_galaxy_selection.py) picks the seeds.
seed = (ext & (d["fluxfrac_radius_50"] > 0.8) & (d["kron_abmag"] < 20)
        & (np.hypot(x, y) > 240))
ngc1317 = np.hypot(-x / 60 - 0.5, y / 60 - 6.27) < 1.8
seed &= ~ngc1317

idx = np.flatnonzero(ext & ~ngc1317 & (np.hypot(x, y) > 240))
tree = cKDTree(np.c_[x[idx], y[idx]])
pairs = tree.query_pairs(30, output_type="ndarray")
a, b = idx[pairs[:, 0]], idx[pairs[:, 1]]
touch = (abs(x[a] - x[b]) < hw[a] + hw[b] + PAD * SCALE) & (abs(y[a] - y[b]) < hh[a] + hh[b] + PAD * SCALE)
n = len(x)
_, group = connected_components(coo_matrix((np.ones(touch.sum()), (a[touch], b[touch])), shape=(n, n)), directed=False)

stars = np.flatnonzero(~ext & (d["kron_abmag"] < 18))
star_tree = cKDTree(np.c_[x[stars], y[stars]])

out = []
for g in np.unique(group[seed]):
    m = np.flatnonzero(group == g)
    flux = np.nansum(d["segment_flux"][m])
    top = m[np.nanargmax(d["segment_flux"][m])]
    x0, x1 = (x[m] - hw[m]).min(), (x[m] + hw[m]).max()
    y0, y1 = (y[m] - hh[m]).min(), (y[m] + hh[m]).max()
    dist, k = star_tree.query([x[top], y[top]])
    out.append(dict(ra=float(d["ra_centroid"][top]), dec=float(d["dec_centroid"][top]), tile=str(d["tile"][top]),
                    pieces=len(m), seeds=int(seed[m].sum()), flux=float(flux),
                    extent=float(max(x1 - x0, y1 - y0)), ell=float(d["ellipticity"][top]),
                    r50=float(d["fluxfrac_radius_50"][top]), mag_top=float(d["kron_abmag"][top]),
                    psf_share=float(d["psf_flux"][top] / d["segment_flux"][top]),
                    star_dist=float(dist), star_mag=float(d["kron_abmag"][stars[k]]),
                    image_flags=int(np.bitwise_or.reduce(d["image_flags"][m]))))
out.sort(key=lambda r: -r["flux"])
json.dump(out, open("data/work/shortlist.json", "w"), indent=1)
print(f"{seed.sum()} entries pass the first rule and become {len(out)} objects")
print(f"pieces of the largest objects: {sorted((r['seeds'] for r in out), reverse=True)[:8]}")
for i, r in enumerate(out[:50]):
    print(f"{i:2d} {r['ra']:.4f} {r['dec']:.4f} {r['tile']} flux {r['flux']:9.1f} ext {r['extent']:5.1f}\" pieces {r['pieces']:3d}/{r['seeds']} "
          f"r50 {r['r50']:4.1f} e {r['ell']:.2f} psf {r['psf_share']:.2f} star {r['star_dist']:4.1f}\" m{r['star_mag']:.1f} fl {r['image_flags']}")
