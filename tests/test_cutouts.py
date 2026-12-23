"""Tests for exploratores.cutouts.

Offline tests use small made-up tiles where every pixel's value encodes its
position, so a shifted, flipped or transposed cutout can't pass.
"""

from pathlib import Path

import astropy.units as u
import numpy as np
import pytest
from astropy.coordinates import SkyCoord

from exploratores.cutouts import Tile, _grid_wcs, cutout_from_tiles, make_cutout

SCALE = 0.055 / 3600  # degrees per pixel
GRID = {"projection": "TAN", "ra_ref": 51.9, "dec_ref": -38.0, "pixel_scale_ref": SCALE,
        "rotation_matrix": [[-1.0, 0.0], [0.0, 1.0]]}


def fake_tile(x0, y0, n=100, level=0.0, **changes):
    """Tile whose pixel at shared-grid (x, y) holds 1000*y + x, plus a level."""
    y, x = np.mgrid[y0 : y0 + n, x0 : x0 + n]
    info = {**GRID, "x_ref": -x0 - 0.5, "y_ref": -y0 - 0.5, **changes}
    return Tile(f"tile_{x0}_{y0}", (1000.0 * y + x + level), info)


def sky(x, y):
    return _grid_wcs({**GRID, "x_ref": -0.5, "y_ref": -0.5}, 0, 0).pixel_to_world(x, y)


def test_cutout_takes_the_right_pixels():
    cut = cutout_from_tiles([fake_tile(200, 300)], sky(250, 340), 10 * 0.055 * u.arcsec)
    assert cut.pixels.shape == (10, 10)
    assert cut.pixels[5, 5] == 340250  # the target
    assert cut.pixels[0, 5] == 335250  # rows are y
    assert cut.pixels[5, 0] == 340245  # columns are x
    assert cut.missing_fraction == 0


def test_cutout_wcs_matches_its_pixels():
    cut = cutout_from_tiles([fake_tile(200, 300)], sky(250, 340), 10 * 0.055 * u.arcsec)
    assert cut.wcs.pixel_to_world(2, 7).separation(sky(247, 342)).mas < 0.01


def test_off_the_edge_is_nan_not_wrapped():
    cut = cutout_from_tiles([fake_tile(200, 300)], sky(200, 340), 10 * 0.055 * u.arcsec)
    assert np.isnan(cut.pixels[:, :5]).all()
    assert cut.pixels[5, 5] == 340200
    assert cut.missing_fraction == pytest.approx(0.5)


def test_tiles_join_exactly_and_seam_is_reported():
    tiles = [fake_tile(200, 300), fake_tile(290, 300, level=-0.25)]  # share 10 columns
    cut = cutout_from_tiles(tiles, sky(300, 340), 20 * 0.055 * u.arcsec)
    assert cut.missing_fraction == 0
    assert cut.pixels[10, 9] == 340299  # first tile wins in the overlap
    assert cut.pixels[10, 10] == 340299.75  # second tile, with its values unchanged
    (seam,) = cut.seams
    assert seam.step == pytest.approx(0.25)
    assert seam.varies == pytest.approx(0)


def test_second_tile_fills_holes():
    first, second = fake_tile(200, 300), fake_tile(200, 300)
    first.pixels[40, 50] = np.nan
    cut = cutout_from_tiles([first, second], sky(250, 340), 10 * 0.055 * u.arcsec)
    assert cut.pixels[5, 5] == 340250


def test_negative_pixels_are_counted():
    tile = fake_tile(200, 300)
    tile.pixels[40, 50] = -5
    assert cutout_from_tiles([tile], sky(250, 340), 10 * 0.055 * u.arcsec).n_negative == 1


def test_different_grids_are_refused():
    with pytest.raises(ValueError, match="different pixel grid"):
        cutout_from_tiles([fake_tile(200, 300), fake_tile(290, 300, ra_ref=53.0)], sky(300, 340), 1 * u.arcsec)


@pytest.mark.network
def test_fornax_core_joins_four_tiles():
    # Expected values: four tiles meet near the core (docs/roman-data-notes.md).
    # First run fetches about 400 MB; later runs use the local copy.
    cache = Path(__file__).parents[1] / "data" / "cache"
    target = SkyCoord(50.67412, -37.20820, unit="deg")
    cut = make_cutout(target, "F158", 60 * u.arcsec, cache_dir=cache)
    assert len(cut.tiles) == 4
    assert cut.missing_fraction < 0.001
    x, y = cut.wcs.world_to_pixel(target)
    assert abs(x - cut.pixels.shape[1] // 2) <= 0.51 and abs(y - cut.pixels.shape[0] // 2) <= 0.51
    # The galaxy's core must land where the WCS says, to within 2 arcsec.
    n = round(2 / 0.055)
    c = cut.pixels.shape[0] // 2
    assert np.nanmedian(cut.pixels[c - n : c + n, c - n : c + n]) > 10 * np.nanmedian(cut.pixels)
    assert all(abs(s.step) < 0.01 for s in cut.seams)
