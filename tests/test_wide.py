"""Tests for exploratores.wide, the script that runs in the Nexus."""

import json
import zipfile

import numpy as np
import pytest

from exploratores.wide import BLOCK, assemble, shrink_tile, write_bundle


def tile(x0, y0, level, n=25):
    y, x = np.mgrid[:n, :n]
    truth = 1000.0 * (y0 // BLOCK + y) + (x0 // BLOCK + x)  # value encodes the position
    return {"data": (truth + level).astype(np.float32), "correction": np.full((n, n), -level, np.float32),
            "edge": np.zeros((n, n), np.float32), "count": np.ones((n, n), np.float32), "x0": x0, "y0": y0}


def test_tiles_land_in_the_right_place_and_seams_are_measured():
    step = 20 * BLOCK  # neighbours share 5 blocks
    tiles = [tile(400, 800, 0.0), tile(400 + step, 800, 0.5), tile(400, 800 + step, -0.25), tile(400 + step, 800 + step, 0.0)]
    joined = assemble(tiles)
    y, x = np.mgrid[:45, :45]
    np.testing.assert_allclose(joined["data"] + joined["correction"], 1000.0 * (20 + y) + (10 + x))
    assert np.abs(joined["seams_before"]).max() == pytest.approx(0.5)  # diagonal pairs only touch at a corner
    assert np.abs(joined["seams_after"]).max() == 0
    assert joined["edge"][10, 24:26].all() and not joined["edge"][10, :20].any()  # the join is marked


def test_misaligned_tiles_are_refused():
    with pytest.raises(ValueError):
        assemble([tile(400, 800, 0.0), tile(400 + 17, 800, 0.0)])


def test_shrinking_keeps_values_holes_and_edges():
    n = 10 * BLOCK
    pixels = np.full((n, n), 3.0, np.float32)
    pixels[:BLOCK, :BLOCK] = np.nan
    pixels[200, 200] = 1e6  # one bad pixel must not matter
    context = np.ones((1, n, n), np.uint32)
    context[0, :, n // 2 :] |= 2
    small = shrink_tile(pixels, context, lambda c: np.where(c[0] & 2, 0.5, 0.0))
    assert np.isnan(small["data"][0, 0]) and small["data"][5, 5] == 3.0
    np.testing.assert_allclose(small["correction"][3], [0] * 5 + [0.5] * 5)
    np.testing.assert_array_equal(small["edge"][3], [0, 0, 0, 0, 1, 1, 0, 0, 0, 0])
    np.testing.assert_array_equal(small["count"][3], [1] * 5 + [2] * 5)


def test_bundle_is_one_zip_that_explains_itself(tmp_path):
    joined = assemble([tile(400, 800, 0.0), tile(400 + 20 * BLOCK, 800, 0.5)])
    result = {f"F158_{k}": v for k, v in joined.items()}
    summary = {"F158": {"tiles": 2, "calibration": ["1.2.0"], "worst_seam_before": 0.5, "worst_seam_after": 0.0,
                        "negative_pixels": 0, "seconds_total": 1.0, "seconds_per_new_tile": 0.5}}
    bundle = write_bundle(result, summary, tmp_path, "test", {"filters": ["F158"]})
    with zipfile.ZipFile(bundle) as z:
        names = {n.split("/")[-1] for n in z.namelist()}
        assert {"map.npz", "run.json", "README.md", "preview.png"} <= names
        run = json.loads(z.read(next(n for n in z.namelist() if n.endswith("run.json"))))
    assert run["filters"]["F158"]["worst_seam_before"] == 0.5
