"""Predict where persistence can leave faint false smudges in a mosaic.

Concept and worked example: ``notebooks/learn/04_false_alarms.ipynb``.

A pixel that was filled up by a bright star keeps releasing a little charge for
some minutes. If the telescope moves in that time, the same detector pixel now
looks at another piece of sky, and the star's afterglow is recorded there. The
archive does not correct or flag this in mosaics.

The place can be worked out, because each mosaic's header lists where every
exposure pointed and when it ran. No individual exposures are needed. What the
header can't tell is how strong each smudge is: that varies between detectors.
"""

from __future__ import annotations

from dataclasses import dataclass

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astropy.wcs import WCS

from exploratores.access import open_coadd

_SIDE = 4088  # science pixels along one side of a detector


@dataclass
class Exposure:
    """One detector during one exposure."""

    name: str
    detector: str  # "WFI01" to "WFI18"
    start: float  # seconds (Unix time)
    end: float
    corners: np.ndarray  # RA, Dec in degrees of the four corners, always in the same order


@dataclass
class Ghost:
    """A place on the sky where a star's afterglow was recorded."""

    ra: float
    dec: float
    delay: float  # seconds from the end of the star's exposure to the start of this one
    star: int  # place of the star in the list given to find_ghosts
    left_by: str  # exposure in which the star filled the pixels
    seen_in: str  # exposure that recorded the afterglow


def read_exposures(file_set_name: str) -> list[Exposure]:
    """The exposures stacked in one mosaic. Reads the header only, about 5 MB."""
    with open_coadd(file_set_name) as model:
        meta = model.meta.individual_image_meta
        names = [str(v) for v in meta["basic"]["filename"]]
        detectors = [str(v) for v in meta["instrument"]["detector"]]
        starts = [Time(str(v)).unix for v in meta["exposure"]["start_time"]]
        ends = [Time(str(v)).unix for v in meta["exposure"]["end_time"]]
        regions = [str(v) for v in meta["wcsinfo"]["s_region"]]
    corners = [np.array(r.split()[-8:], dtype=float).reshape(4, 2) for r in regions]
    return [Exposure(*row) for row in zip(names, detectors, starts, ends, corners)]


def _projective(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    """3 x 3 matrix that carries four corners onto four others (a homography)."""
    rows, values = [], []
    for (x, y), (p, q) in zip(source, target):
        rows += [[x, y, 1, 0, 0, 0, -p * x, -p * y], [0, 0, 0, x, y, 1, -q * x, -q * y]]
        values += [p, q]
    return np.append(np.linalg.solve(rows, values), 1).reshape(3, 3)


def _carry(matrix: np.ndarray, points: np.ndarray) -> np.ndarray:
    moved = np.column_stack([points, np.ones(len(points))]) @ matrix.T
    return moved[:, :2] / moved[:, 2:]


def find_ghosts(stars: SkyCoord, exposures: list[Exposure], max_delay: u.Quantity = 5 * u.min,
                min_shift: u.Quantity = 3 * u.arcsec) -> list[Ghost]:
    """Every place where the afterglow of ``stars`` can have been recorded.

    ``stars`` should be the saturated ones. Include exposures in other filters
    if they were taken shortly before: persistence doesn't care about filters.
    Moves smaller than ``min_shift`` are skipped, because the ghost then falls on
    the star itself. The same place can be listed more than once.

    Detector distortion cancels, because star and ghost sit on the same pixel. So
    the four corners of each exposure are enough to place a ghost.
    """
    stars = stars.reshape(-1)  # also accept a single position
    wcs = WCS(naxis=2)  # a flat map around the first star, in arcseconds
    wcs.wcs.ctype, wcs.wcs.crval = ["RA---TAN", "DEC--TAN"], [stars.ra.deg[0], stars.dec.deg[0]]
    wcs.wcs.cdelt = [-1 / 3600, 1 / 3600]
    square = np.array([[0, 0], [_SIDE, 0], [_SIDE, _SIDE], [0, _SIDE]], dtype=float)
    to_sky = [_projective(square, wcs.wcs_world2pix(e.corners, 0)) for e in exposures]
    flat = wcs.wcs_world2pix(np.column_stack([stars.ra.deg, stars.dec.deg]), 0)

    found = []
    for first, sky in zip(exposures, to_sky):
        pixel = _carry(np.linalg.inv(sky), flat)
        hit = np.flatnonzero(((pixel >= 0) & (pixel <= _SIDE)).all(axis=1))
        if not len(hit):
            continue
        for later, later_sky in zip(exposures, to_sky):
            delay = later.start - first.end
            if later.detector != first.detector or not 0 <= delay <= max_delay.to_value(u.s):
                continue
            place = _carry(later_sky, pixel[hit])
            moved = np.hypot(*(place - flat[hit]).T) > min_shift.to_value(u.arcsec)
            for i, (ra, dec) in zip(hit[moved], wcs.wcs_pix2world(place[moved], 0)):
                found.append(Ghost(float(ra), float(dec), delay, int(i), first.name, later.name))
    return found


def ghost_mask(shape: tuple[int, int], ghosts: list[Ghost], wcs: WCS, radius: float = 12) -> np.ndarray:
    """Mask of discs around the ghosts. ``wcs`` belongs to the image the mask is for."""
    mask = np.zeros(shape, dtype=bool)
    if not ghosts:
        return mask
    xs, ys = wcs.world_to_pixel_values([g.ra for g in ghosts], [g.dec for g in ghosts])
    for x, y in zip(xs, ys):
        x0, y0 = max(int(x - radius), 0), max(int(y - radius), 0)
        x1, y1 = min(int(x + radius) + 2, shape[1]), min(int(y + radius) + 2, shape[0])
        if x1 > x0 and y1 > y0:
            yy, xx = np.ogrid[y0:y1, x0:x1]
            mask[y0:y1, x0:x1] |= np.hypot(yy - y, xx - x) <= radius
    return mask
