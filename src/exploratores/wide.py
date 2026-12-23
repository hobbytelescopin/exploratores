"""Make a small, wide map of a large galaxy by shrinking each tile as it streams.

Full mosaics of a wide field are many gigabytes, so this is meant to run in the
Roman Research Nexus, next to the data. It fetches one tile at a time, averages
it down (40 x 40 pixels become one, about 2.2 arcsec), and throws the full tile
away. Each run ends with one dated zip file: the map, a picture, and a report
that explains the contents and records timings and quality numbers.

    PYTHONPATH=src python -m exploratores.wide

It can be stopped and started again: finished tiles are kept and skipped.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import time
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord

from exploratores.access import find_skycell_coadds, open_coadd
from exploratores.artifacts import exposure_footprints
from exploratores.background import BackgroundSolution, solve_field

BLOCK = 40  # must divide both the tile size (5000) and the tile spacing (4800)
FORNAX_A = SkyCoord(50.67412, -37.20820, unit="deg")
LAYERS = ("data", "correction", "edge", "count")


def shrink_tile(pixels: np.ndarray, context: np.ndarray, correction_for) -> dict[str, np.ndarray]:
    """Average one tile down to a small map per layer.

    data: median brightness as delivered. correction: amount to ADD to remove
    tile seams. edge: 1 where an exposure's outline crosses. count: number of
    exposures. ``correction_for`` turns a context array into a correction map.
    """
    ny, nx = (s // BLOCK for s in pixels.shape)

    def blocks(a: np.ndarray, size: int) -> np.ndarray:
        return a[: ny * size, : nx * size].reshape(ny, size, nx, size).transpose(0, 2, 1, 3).reshape(ny, nx, -1)

    # Exposure outlines are huge, so every fourth pixel of the context is plenty.
    context = context[:, 2::4, 2::4]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # blocks with no data give NaN, as intended
        data = np.nanmedian(blocks(pixels, BLOCK), axis=2)
        correction = np.nanmean(blocks(correction_for(context), BLOCK // 4), axis=2)

    maps = exposure_footprints(context, BLOCK // 4)
    edge = np.zeros((ny, nx), dtype=bool)
    down, across = (maps[:, 1:] != maps[:, :-1]).any(axis=0), (maps[:, :, 1:] != maps[:, :, :-1]).any(axis=0)
    edge[1:] |= down
    edge[:-1] |= down
    edge[:, 1:] |= across
    edge[:, :-1] |= across
    return {"data": data.astype(np.float32), "correction": correction.astype(np.float32),
            "edge": edge.astype(np.float32), "count": maps.sum(axis=0).astype(np.float32)}


def assemble(tiles: list[dict]) -> dict:
    """Place shrunken tiles on one map, and measure how well neighbours agree.

    Each tile is a dict with the LAYERS plus x0 and y0, its position on the
    pixel grid shared by all tiles.
    """
    x_min, y_min = min(t["x0"] for t in tiles), min(t["y0"] for t in tiles)
    for t in tiles:
        if (t["x0"] - x_min) % BLOCK or (t["y0"] - y_min) % BLOCK:
            raise ValueError(f"Tiles are not spaced by a whole number of {BLOCK}-pixel blocks")
    place = [((t["y0"] - y_min) // BLOCK, (t["x0"] - x_min) // BLOCK) for t in tiles]
    ny = max(r + t["data"].shape[0] for (r, _), t in zip(place, tiles))
    nx = max(c + t["data"].shape[1] for (_, c), t in zip(place, tiles))
    out = {layer: np.full((ny, nx), np.nan, dtype=np.float32) for layer in LAYERS}
    owner = np.full((ny, nx), -1)

    before, after = [], []
    for i, ((r, c), tile) in enumerate(zip(place, tiles)):
        window = (slice(r, r + tile["data"].shape[0]), slice(c, c + tile["data"].shape[1]))
        shared = owner[window] >= 0
        for j in np.unique(owner[window][shared]):
            both = owner[window] == j
            raw = out["data"][window][both] - tile["data"][both]
            fixed = raw + out["correction"][window][both] - tile["correction"][both]
            if np.isfinite(raw).sum() >= 100:  # skip pairs that only touch at a corner
                before.append(float(np.nanmedian(raw)))
                after.append(float(np.nanmedian(fixed)))
        fill = ~shared & np.isfinite(tile["data"])
        for layer in LAYERS:
            out[layer][window][fill] = tile[layer][fill]
        owner[window][fill] = i
    # Mark joins between tiles as edges too.
    for a, b in ((np.s_[1:, :], np.s_[:-1, :]), (np.s_[:, 1:], np.s_[:, :-1])):
        join = (owner[a] != owner[b]) & (owner[a] >= 0) & (owner[b] >= 0)
        out["edge"][a][join] = out["edge"][b][join] = 1
    return {**out, "x0": x_min, "y0": y_min, "seams_before": np.array(before), "seams_after": np.array(after)}


def _with_retries(action, tries: int = 5):
    for attempt in range(tries):
        try:
            return action()
        except Exception:  # the archive now and then fails for a moment
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))


def _process(name: str, solution: BackgroundSolution, folder: Path) -> None:
    path = folder / f"{name}.npz"
    if path.exists():
        return
    start = time.perf_counter()
    with open_coadd(name) as model:
        grid = model.meta.wcsinfo
        info = {k: float(grid[k]) for k in ("x_ref", "y_ref", "ra_ref", "dec_ref", "pixel_scale_ref")}
        version = str(model.meta.calibration_software_version)
        pixels, context = np.array(model["data"]), np.array(model["context"])
    fetched = time.perf_counter()
    small = shrink_tile(pixels, context, lambda c: solution.correction(name, c))
    seconds = {"fetch_seconds": fetched - start, "shrink_seconds": time.perf_counter() - fetched}
    partial = path.with_suffix(".partial.npz")
    np.savez_compressed(partial, **small, **info, **seconds, calibration=version, n_negative=int((pixels < 0).sum()),
                        x0=int(np.floor(-info["x_ref"])), y0=int(np.floor(-info["y_ref"])))
    partial.replace(path)


def make_map(
    center: SkyCoord, filters: list[str], radius: u.Quantity, out: Path, workers: int = 3
) -> tuple[dict, dict]:
    """Shrink and join every tile. Returns the arrays, and a summary of the run per filter."""
    work = out / "wide_tiles"
    work.mkdir(parents=True, exist_ok=True)
    result: dict = {"center": [center.ra.deg, center.dec.deg], "block": BLOCK}
    summary: dict = {}
    for name in filters:
        start = time.time()
        rows = _with_retries(lambda: find_skycell_coadds(center, name, radius))
        names = [str(n) for n in rows["fileSetName"]]
        print(f"{name}: {len(names)} tiles. Reading background records first...", flush=True)
        solution = _with_retries(lambda: solve_field(center, name, work / f"background_{name}.json"))
        # Tiles on a neighbouring pixel grid can't be joined without resampling: leave them out.
        regions = [n.split("x")[0] for n in names]
        region = max(set(regions), key=regions.count)
        skipped = [n for n in names if n.split("x")[0] != region]
        names = [n for n in names if n.split("x")[0] == region and n in solution.tiles]
        reused = sum((work / f"{n}.npz").exists() for n in names)
        records_done = time.time()
        with ThreadPoolExecutor(workers) as pool:
            jobs = [pool.submit(_with_retries, lambda n=n: _process(n, solution, work)) for n in names]
            for done, job in enumerate(as_completed(jobs), 1):
                job.result()
                if done % 5 == 0 or done == len(jobs):
                    print(f"  {done}/{len(jobs)} tiles, {time.time() - start:.0f} s", flush=True)
        tiles_done = time.time()

        tiles = [dict(np.load(work / f"{n}.npz")) for n in names]
        joined = assemble([{**t, "x0": int(t["x0"]), "y0": int(t["y0"])} for t in tiles])
        for key, value in joined.items():
            result[f"{name}_{key}"] = value
        for key in ("ra_ref", "dec_ref", "pixel_scale_ref"):
            result[f"{name}_{key}"] = float(tiles[0][key])

        def worst(seams: np.ndarray) -> float:
            return float(np.abs(seams).max()) if len(seams) else 0.0

        timed = [t for t in tiles if "fetch_seconds" in t]
        new = len(names) - reused
        info = {
            "tiles": len(names),
            "tiles_reused_from_earlier_run": reused,
            "tiles_skipped_other_grid": skipped,
            "calibration": sorted({str(t["calibration"]) for t in tiles}),
            "worst_seam_before": worst(joined["seams_before"]),
            "worst_seam_after": worst(joined["seams_after"]),
            "negative_pixels": sum(int(t["n_negative"]) for t in tiles),
            "missing_fraction_inside_map": float(np.isnan(joined["data"]).mean()),
            "seconds_total": round(time.time() - start, 1),
            "seconds_background_records": round(records_done - start, 1),
            "seconds_per_new_tile": round((tiles_done - records_done) / new, 2) if new else None,
            "worker_seconds_fetching": round(float(np.mean([t["fetch_seconds"] for t in timed])), 2) if timed else None,
            "worker_seconds_shrinking": round(float(np.mean([t["shrink_seconds"] for t in timed])), 2) if timed else None,
        }
        summary[name] = info
        print(f"  worst seam {info['worst_seam_before']:.5f} -> {info['worst_seam_after']:.5f} MJy/sr; "
              f"{info['seconds_per_new_tile']} s per tile", flush=True)
    return result, summary


CONTENTS = """## What is in map.npz

Open with `numpy.load`. For each filter (for example F158):

- `F158_data`: brightness as delivered, MJy/sr, median of each 40 x 40 pixel block. Row 0 is south, column 0 is east. NaN = no data. The sky glow is NOT subtracted.
- `F158_correction`: ADD this to remove the steps between tiles. It does not fix steps along detector edges.
- `F158_edge`: 1 where a detector outline or a join between tiles crosses. Distrust features lying along these.
- `F158_count`: number of exposures.
- `F158_x0`, `F158_y0`: position of the first pixel on the full-resolution grid shared by all tiles.
- `F158_ra_ref`, `F158_dec_ref`, `F158_pixel_scale_ref` (degrees): the sky position of that grid's origin, and its scale. North is up, east is left.
- `F158_seams_before`, `F158_seams_after`: the step between each pair of neighbouring tiles.

## Caution

After correction the sky can slope gently across the field, so absolute brightness is not reliable (docs/seams-plan.md, problem C).
"""


def write_bundle(result: dict, summary: dict, out: Path, label: str, settings: dict) -> Path:
    """Put one run in a dated folder (data, picture, report) and zip it for download."""
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M")
    folder = out / "runs" / f"{label}_{stamp}"
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(folder / "map.npz", **result)
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                                cwd=Path(__file__).parent, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown"
    run = {
        "target": label, "made_utc": stamp, "code_commit": commit, "settings": settings,
        "machine": {"system": platform.system(), "python": platform.python_version(), "cores": os.cpu_count(),
                    "packages": {p: version(p) for p in ("numpy", "astropy", "astroquery", "asdf", "roman_datamodels")}},
        "filters": summary,
    }
    (folder / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")

    rows = "\n".join(
        f"| {f} | {i['tiles']} | {', '.join(i['calibration'])} | {i['worst_seam_before']:.5f} | {i['worst_seam_after']:.5f} "
        f"| {i['negative_pixels']} | {i['seconds_total']:.0f} | {i['seconds_per_new_tile']} |" for f, i in summary.items())
    (folder / "README.md").write_text(
        f"# {label}, {stamp} UTC\n\nMade by `exploratores.wide`, commit {commit}. Settings: {settings}.\n\n"
        "| Filter | Tiles | Calibration | Worst seam before | After (MJy/sr) | Negative pixels | Seconds | Seconds per tile |\n"
        f"|---|---|---|---|---|---|---|---|\n{rows}\n\nFull details are in run.json. preview.png is for a quick look only.\n\n{CONTENTS}",
        encoding="utf-8")
    try:
        _preview(result, list(summary), folder / "preview.png")
    except Exception as error:  # a missing picture must not cost us the data
        print(f"  (no preview: {error})", flush=True)
    return Path(shutil.make_archive(str(folder), "zip", folder.parent, folder.name))


def _preview(result: dict, filters: list[str], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(filters), figsize=(6 * len(filters), 6), layout="constrained", squeeze=False)
    for ax, name in zip(axes[0], filters):
        image = result[f"{name}_data"] + result[f"{name}_correction"]
        low, high = np.nanpercentile(image, [2, 99.5])
        shown = np.log10(np.clip((image - low) / (high - low), 0, 1) * 300 + 1)
        ax.imshow(shown, origin="lower", cmap="cividis")
        ax.set(title=f"{name}, tile seams corrected", xlabel="blocks (east is left)", ylabel="blocks (north is up)")
    fig.savefig(path, dpi=80)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Shrink the Fornax A field to one small file.")
    parser.add_argument("--filters", nargs="+", default=["F146", "F158", "F062"])
    parser.add_argument("--radius", type=float, default=13.0, help="arcminutes")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    warnings.filterwarnings("ignore")
    result, summary = make_map(FORNAX_A, args.filters, args.radius * u.arcmin, args.out, args.workers)
    settings = {"filters": args.filters, "radius_arcmin": args.radius, "workers": args.workers}
    bundle = write_bundle(result, summary, args.out, "fornax-a", settings)
    print(f"\nDONE. Everything is in one file: {bundle} ({bundle.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
