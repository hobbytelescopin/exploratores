"""Tests for exploratores.background."""

from pathlib import Path

import astropy.units as u
import numpy as np
import pytest
from astropy.coordinates import SkyCoord

from exploratores.access import open_coadd
from exploratores.background import (
    BackgroundSolution,
    ExposureLevels,
    mean_level_map,
    read_exposure_levels,
    solve_common_levels,
    solve_field,
)
from exploratores.cutouts import Tile, _grid_wcs, cutout_from_tiles, load_tile, make_cutout

GRID = {"projection": "TAN", "ra_ref": 51.9, "dec_ref": -38.0, "pixel_scale_ref": 0.055 / 3600,
        "rotation_matrix": [[-1.0, 0.0], [0.0, 1.0]]}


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


# ---------- the whole correction, on simulated exposures ----------

FAINT = 10 ** (-0.4 * 29) * 3631 / np.radians(1 / 3600) ** 2 / 1e6  # 29 mag/arcsec^2, in MJy/sr


def simulated_field(loop: float):
    """Two overlapping tiles made the way the archive makes them.

    Six exposures with different background errors cover a sky that holds a smooth
    slope and a faint loop crossing the seam. Each tile matches its exposures by
    itself, with its lowest level set to zero, which creates a seam.
    """
    height, width = 100, 190
    y, x = np.mgrid[:height, :width]
    ring = np.abs(np.hypot(x - 95, y - 20) - 45) < 4
    sky = 0.2 + 0.0005 * x + loop * ring
    errors = [0.010, -0.004, 0.013, 0.002, -0.015, 0.007]
    covers = [(x >= a) & (x < b) for a, b in [(0, 70), (0, 130), (40, 190), (60, 190), (105, 190), (0, 110)]]

    tiles, records = [], []
    for name, x0 in (("left", 0), ("right", 90)):
        window = slice(x0, x0 + 100)
        seen = [k for k in range(6) if covers[k][:, window].any()]
        levels = np.array([errors[k] for k in seen])
        levels -= levels.min()
        context = np.zeros((1, height, 100), dtype=np.uint32)
        total, count = np.zeros((height, 100)), np.zeros((height, 100))
        for bit, (k, level) in enumerate(zip(seen, levels)):
            inside = covers[k][:, window]
            context[0] |= inside.astype(np.uint32) << np.uint32(bit)
            total += inside * (sky[:, window] + errors[k] - level)
            count += inside
        info = {**GRID, "x_ref": -x0 - 0.5, "y_ref": -0.5}
        tiles.append(Tile(name, total / count, info))
        records.append((ExposureLevels(name, [f"exp{k}" for k in seen], levels), context))
    solution = BackgroundSolution.from_levels([r for r, _ in records])
    for tile, (record, context) in zip(tiles, records):
        tile.correction = solution.correction(tile.name, context)
    return tiles, ring


def field_cutout(tiles):
    center = _grid_wcs({**GRID, "x_ref": -0.5, "y_ref": -0.5}, 0, 0).pixel_to_world(95, 50)
    return cutout_from_tiles(tiles, center, 100 * 0.055 * u.arcsec)


def test_correction_removes_seam_and_keeps_a_planted_loop():
    tiles, ring = simulated_field(loop=FAINT)
    cut = field_cutout(tiles)
    assert abs(cut.seams_before[0].step) > 10 * FAINT  # the seam would swamp the loop
    assert abs(cut.seams[0].step) < 0.01 * FAINT

    # Same sky without the loop: the difference must be the loop, at full brightness.
    plain = field_cutout(simulated_field(loop=0)[0])
    difference = cut.pixels - plain.pixels
    ring = ring[:, 45:145]
    assert np.median(difference[ring]) == pytest.approx(FAINT, rel=0.01)
    assert np.abs(difference[~ring]).max() < 0.01 * FAINT

    # Side by side with its surroundings, once the known slope is removed.
    flat = cut.pixels - 0.0005 * np.arange(45, 145)
    assert np.median(flat[ring]) - np.median(flat[~ring]) == pytest.approx(FAINT, rel=0.05)


def test_original_pixels_can_be_recovered():
    tiles, _ = simulated_field(loop=0)
    cut = field_cutout(tiles)
    for tile in tiles:
        tile.correction = None
    original = field_cutout(tiles)
    assert original.correction is None and original.seams_before is None
    np.testing.assert_allclose(cut.pixels - cut.correction, original.pixels, atol=1e-7)


def test_mixing_corrected_and_uncorrected_tiles_is_refused():
    tiles, _ = simulated_field(loop=0)
    tiles[1].correction = None
    with pytest.raises(ValueError, match="or none"):
        field_cutout(tiles)


def test_solution_survives_saving(tmp_path):
    solution = BackgroundSolution.from_levels([ExposureLevels("t", ["a", "b"], np.array([0.0, 0.01]))])
    solution.save(tmp_path / "s.json")
    loaded = BackgroundSolution.load(tmp_path / "s.json")
    assert loaded.common == solution.common
    with pytest.raises(ValueError, match="not part of"):
        loaded.correction("other", np.zeros((1, 2, 2), dtype=np.uint32))


@pytest.mark.network
def test_correction_removes_fornax_seams(tmp_path):
    cache = Path(__file__).parents[1] / "data" / "cache"
    target = SkyCoord(50.67412, -37.20820, unit="deg")
    solution = solve_field(target, "F158", tmp_path / "f158.json", radius=60 * u.arcsec)
    cut = make_cutout(target, "F158", 60 * u.arcsec, cache_dir=cache, background=solution)
    assert max(abs(s.step) for s in cut.seams_before) > 0.002
    assert max(abs(s.step) for s in cut.seams) < 0.0001


def test_correction_that_makes_seams_worse_is_rejected():
    tiles, _ = simulated_field(loop=0)
    for tile in tiles:
        tile.correction = -tile.correction  # the wrong way round
    cut = field_cutout(tiles)
    assert cut.correction is None
    assert any("rejected" in flag for flag in cut.flags)
    for tile in tiles:
        tile.correction = None
    np.testing.assert_array_equal(cut.pixels, field_cutout(tiles).pixels)


def test_consistent_records_need_no_correction():
    # If the archive starts using one level per exposure, the correction must vanish.
    levels = {f"exp{i}": 0.001 * i for i in range(10)}
    records = [ExposureLevels(f"tile{k}", names, np.array([levels[n] for n in names]))
               for k, names in enumerate([[f"exp{i}" for i in range(s, s + 6)] for s in (0, 2, 4)])]
    solution = BackgroundSolution.from_levels(records)
    for r in records:
        np.testing.assert_allclose([solution.common[e] for e in r.exposures], r.levels, atol=1e-6)
