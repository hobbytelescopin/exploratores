"""Quality tracking: how large are the processing artifacts, and are they shrinking?

Each measurement is one line in a CSV file, together with the calibration version
that made the data. Re-measuring the SAME tiles after the archive reprocesses
them shows whether calibration improved. Measuring new fields shows how good new
data is, but differs for other reasons too (depth, filter, crowding), so
compare like with like.

What to watch is the SIZE of the jump at detector edges, not how many cutouts
contain an edge: every stack of exposures has edges, however good it is.
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from exploratores.access import open_coadd, parse_product_name
from exploratores.artifacts import measure_edge_steps


def measure_tile(file_set_name: str) -> dict:
    """Measure one mosaic, always from a fresh copy (about 100 MB), never a cached one."""
    with open_coadd(file_set_name) as model:
        pixels = np.array(model["data"])
        context = np.array(model["context"])
        meta = model.meta
        reference = meta.individual_image_meta["ref_file"]["crds"][0]
        reference = reference["context"] if hasattr(reference, "keys") else str(reference).split("'")[3]
        version, made = str(meta.calibration_software_version), str(meta.file_date)
        observed = str(meta.coadd_info.time_mean)
    name = parse_product_name(f"{file_set_name}_coadd.asdf")
    steps = measure_edge_steps(pixels, context)
    return {
        "measured": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "tile": file_set_name,
        "filter": name["filter"],
        "observed": observed[:10],
        "file_made": made[:10],
        "calibration": version,
        "references": reference,
        "edge_jump": round(steps.excess, 6),
        "edge_rms": round(steps.typical, 6),
        "control_rms": round(steps.control, 6),
        "background": round(float(np.nanmedian(pixels)), 5),
        "negative_pixels": int((pixels < 0).sum()),
        "missing_fraction": round(float(np.isnan(pixels).mean()), 6),
    }


def append_record(path: str | Path, record: dict) -> bool:
    """Add one line to the history. Returns False if this exact version is already there."""
    path = Path(path)
    same = ("tile", "file_made", "calibration", "references")
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != list(record):
                raise ValueError(f"{path} has different columns from this record")
            if any(all(row[k] == str(record[k]) for k in same) for row in reader):
                return False
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(record), lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(record)
    return True


# Blank-sky tiles in the Fornax A field, away from the galaxy, measured in every filter.
# Don't change this list: the trend only means something if the tiles stay the same.
BENCHMARK_SKYCELLS = ("052m38x66y60", "052m38x65y58", "052m38x62y62")
BENCHMARK_SUBSETS = {"F213": "v01001001001001", "F062": "v01001001002001",
                     "F158": "v01001001003001", "F146": "v01001001004001"}


def benchmark_tiles() -> list[str]:
    return [f"r01060_p_{subset}_{cell}_{name.lower()}"
            for name, subset in BENCHMARK_SUBSETS.items() for cell in BENCHMARK_SKYCELLS]


def update_history(path: str | Path = "docs/qc/edge-history.csv") -> int:
    """Measure every benchmark tile (about 1.2 GB) and record the ones that changed."""
    return sum(append_record(path, measure_tile(name)) for name in benchmark_tiles())


if __name__ == "__main__":
    print(f"{update_history()} new measurements added")
