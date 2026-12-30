"""Tests for exploratores.persistence."""

import astropy.units as u
import numpy as np
import pytest
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS

from exploratores.persistence import Exposure, find_ghosts, ghost_mask, read_exposures

COS = np.cos(np.radians(-37.0))


def exposure(name, start, east=0.0, north=0.0, detector="WFI01"):
    """A 450 arcsec square detector that took 360 s, moved by some arcseconds."""
    half = 225 / 3600
    ra, dec = 50 + east / 3600 / COS, -37 + north / 3600
    corners = [[ra + sx * half / COS, dec + sy * half] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return Exposure(name, detector, start, start + 360, np.array(corners))


STAR = SkyCoord(50.0, -37.0, unit="deg")


def test_ghost_lands_where_the_telescope_moved():
    ghosts = find_ghosts(STAR, [exposure("a", 0), exposure("b", 410, east=100, north=-60)])
    assert len(ghosts) == 1  # and none backwards in time, from b to a
    g = ghosts[0]
    assert (g.left_by, g.seen_in, g.delay) == ("a", "b", 50)
    assert (g.ra - 50) * COS * 3600 == pytest.approx(100, abs=0.2)
    assert (g.dec + 37) * 3600 == pytest.approx(-60, abs=0.2)


@pytest.mark.parametrize("later", [
    exposure("b", 410, east=100, detector="WFI02"),  # another detector was never exposed to the star
    exposure("b", 4000, east=100),  # the afterglow has faded
    exposure("b", 410, east=1),  # hardly moved: the ghost is under the star
])
def test_no_ghost(later):
    assert find_ghosts(STAR, [exposure("a", 0), later]) == []


def test_star_outside_the_detector_leaves_no_ghost():
    far = SkyCoord(50.2, -37.0, unit="deg")
    assert find_ghosts(far, [exposure("a", 0), exposure("b", 410, east=100)]) == []


def test_mask_marks_the_ghost():
    wcs = WCS(naxis=2)
    wcs.wcs.ctype, wcs.wcs.crval = ["RA---TAN", "DEC--TAN"], [50, -37]
    wcs.wcs.crpix, wcs.wcs.cdelt = [201, 201], [-0.5 / 3600, 0.5 / 3600]
    ghosts = find_ghosts(STAR, [exposure("a", 0), exposure("b", 410, east=50)])
    mask = ghost_mask((401, 401), ghosts, wcs, radius=5)
    assert mask[200, 100] and not mask[200, 200]
    assert 60 < mask.sum() < 100
    assert not ghost_mask((401, 401), [], wcs).any()


@pytest.mark.network
def test_exposures_of_a_real_mosaic():
    exposures = read_exposures("r01060_p_v01001001003001_052m38x64y60_f158")
    assert len(exposures) == 44
    assert all(340 < e.end - e.start < 380 for e in exposures)
    assert exposures[0].corners == pytest.approx(np.array([[50.6, -37.2]] * 4), abs=0.3)
