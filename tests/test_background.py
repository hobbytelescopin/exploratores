"""Tests for exploratores.background."""

from pathlib import Path

import numpy as np
import pytest

from exploratores.access import open_coadd
from exploratores.background import ExposureLevels, mean_level_map, read_exposure_levels, solve_common_levels
from exploratores.cutouts import load_tile


def test_mean_level_map_reads_the_switches():
    context = np.zeros((2, 1, 4), dtype=np.uint32)
    context[0, 0] = [0b01, 0b11, 0, 1 << 31]
    context[1, 0, 1] = 0b1  # exposure 32 lives in the second plane
    levels = np.zeros(33)
    levels[[0, 1, 31, 32]] = [1.0, 2.0, 5.0, 6.0]
    np.testing.assert_allclose(mean_level_map(context, levels), [[1.0, 3.0, np.nan, 5.0]])


def test_mean_level_map_rejects_too_many_levels():
    with pytest.raises(ValueError):
        mean_level_map(np.zeros((1, 2, 2), dtype=np.uint32), np.zeros(33))


def test_solver_recovers_known_levels():
    rng = np.random.default_rng(1)
    truth = {f"exp{i}": v for i, v in enumerate(rng.normal(0, 0.01, 30))}
    tiles = []
    for k in range(12):
        names = [f"exp{i}" for i in range(2 * k, 2 * k + 8)]
        tiles.append(ExposureLevels(f"tile{k}", names, np.array([truth[e] for e in names]) + rng.normal(0, 0.05)))
    tiles[3].levels[2] += 1.0  # one bad entry must not spoil the rest
    common, misfit = solve_common_levels(tiles)
    expected = np.array([truth[e] for e in common])
    np.testing.assert_allclose(list(common.values()), expected - expected.mean(), atol=1e-5)
    assert misfit < 1e-5


@pytest.mark.network
def test_levels_predict_the_seam_between_two_fornax_tiles():
    # Measured 2026-12-22: the F158 step here is 0.0024 MJy/sr (docs/seams-plan.md).
    cache = Path(__file__).parents[1] / "data" / "cache"
    lower, upper = (f"r01060_p_v01001001003001_052m38x64{y}_f158" for y in ("y60", "y61"))

    def edge(name, rows):
        with open_coadd(name) as model:
            context = np.array(model["context"])[:, rows]
        return load_tile(name, cache_dir=cache).pixels[rows], mean_level_map(context, read_exposure_levels(name).levels)

    a, level_a = edge(lower, slice(4800, 5000))  # the same strip of sky in both tiles
    b, level_b = edge(upper, slice(0, 200))
    assert np.nanmedian(a - b) == pytest.approx(0.0024, abs=0.0002)
    assert abs(np.nanmedian((a + level_a) - (b + level_b))) < 0.0001
