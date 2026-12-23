"""Cut small images out of Roman L3 mosaics, joining neighbouring tiles.

Concept and worked example: ``notebooks/learn/01_sky_coordinates_and_cutouts.ipynb``.

Tiles from the same part of the sky share one pixel grid, so joining them is an
exact shift with no resampling. Their background levels can differ slightly,
though, which leaves faint steps ("seams") where tiles meet. Each cutout
measures and reports its seams so they are not mistaken for real features.

By default pixel values are exactly as delivered. Pass ``background`` to
``make_cutout`` to remove the seams (see ``background.py``); the cutout then
also holds the correction, so the original pixels can always be recovered.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS
from astroquery.mast import MastMissions

from exploratores.access import find_skycell_coadds, open_coadd, parse_product_name
from exploratores.artifacts import detector_edges
from exploratores.background import BackgroundSolution

# What defines a pixel grid. Tiles must agree on all of these to be joined.
_GRID_KEYS = ("projection", "ra_ref", "dec_ref", "pixel_scale_ref", "rotation_matrix")


@dataclass
class Tile:
    """One array of one mosaic, plus the header values that place it on the sky."""

    name: str
    pixels: np.ndarray  # indexed [y, x]
    info: dict  # the _GRID_KEYS plus x_ref, y_ref
    correction: np.ndarray | None = None  # amount to add to each pixel; pixels stay untouched
    edges: np.ndarray | None = None  # mask of pixels close to a detector edge

    @property
    def x0(self) -> int:
        """Column of this tile's first pixel, on the grid shared by its neighbours."""
        return int(np.floor(-self.info["x_ref"]))

    @property
    def y0(self) -> int:
        return int(np.floor(-self.info["y_ref"]))


@dataclass
class Seam:
    """Brightness step between two tiles, measured on the sky they share."""

    tiles: tuple[str, str]
    step: float  # median of (first - second), in the units of the image
    varies: float  # how much the step changes along the seam (max - min)


@dataclass
class Cutout:
    pixels: np.ndarray  # indexed [y, x]; NaN where there is no data; corrected if asked for
    wcs: WCS  # sky address of every pixel
    tiles: list[str]  # source files, for traceability
    seams: list[Seam]
    missing_fraction: float
    n_negative: int  # the sky is not subtracted in L3 "data", so these are suspect
    correction: np.ndarray | None = None  # what was added; pixels - correction = as delivered
    seams_before: list[Seam] | None = None  # the seams without the correction
    edges: np.ndarray | None = None  # mask: near a detector edge or a join between tiles
    flags: list[str] = field(default_factory=list)  # quality warnings, in plain language


def load_tile(file_set_name: str, array: str = "data", cache_dir: str | Path | None = None) -> Tile:
    """Load one full array ("data", "err", "weight" or "context") of a mosaic.

    This fetches about 100 MB. With ``cache_dir`` set, a local copy is kept and
    reused. Keep that folder out of Git.
    """
    path = Path(cache_dir) / f"{file_set_name}_{array}.npz" if cache_dir else None
    if path and path.exists():
        with np.load(path) as saved:
            return Tile(file_set_name, saved["pixels"], json.loads(str(saved["info"])))

    with open_coadd(file_set_name) as model:
        header = model.meta.wcsinfo
        info = {k: header[k] for k in (*_GRID_KEYS, "x_ref", "y_ref")}
        info["rotation_matrix"] = [list(row) for row in info["rotation_matrix"]]
        pixels = np.array(model[array])

    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Write under a temporary name first, so a crash can't leave half a file.
        partial = path.with_name(f"{path.stem}.{os.getpid()}.partial.npz")
        # "context" is highly repetitive and shrinks a lot; the others don't.
        save = np.savez_compressed if array == "context" else np.savez
        save(partial, pixels=pixels, info=json.dumps(info))
        partial.replace(path)
    return Tile(file_set_name, pixels, info)


def _grid_wcs(info: dict, x_corner: int, y_corner: int) -> WCS:
    """WCS for an image whose first pixel is at (x_corner, y_corner) on the shared grid."""
    if info["projection"] != "TAN":
        raise ValueError(f"Unsupported projection: {info['projection']}")
    x_ref = info["x_ref"] + np.floor(-info["x_ref"]) - x_corner
    y_ref = info["y_ref"] + np.floor(-info["y_ref"]) - y_corner
    wcs = WCS(naxis=2)
    wcs.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    wcs.wcs.crval = [info["ra_ref"], info["dec_ref"]]
    wcs.wcs.crpix = [x_ref + 1, y_ref + 1]  # this standard counts from 1, like MATLAB
    wcs.wcs.cd = np.array(info["rotation_matrix"]) * info["pixel_scale_ref"]
    return wcs


def _measure_seam(a: Tile, b: Tile, corrected: bool = False, segments: int = 10) -> Seam | None:
    """Compare two tiles where they overlap. None if they don't share any data."""
    x0, y0 = max(a.x0, b.x0), max(a.y0, b.y0)
    x1 = min(a.x0 + a.pixels.shape[1], b.x0 + b.pixels.shape[1])
    y1 = min(a.y0 + a.pixels.shape[0], b.y0 + b.pixels.shape[0])
    if x1 <= x0 or y1 <= y0:
        return None

    def shared(tile: Tile) -> np.ndarray:
        part = (slice(y0 - tile.y0, y1 - tile.y0), slice(x0 - tile.x0, x1 - tile.x0))
        return tile.pixels[part] + tile.correction[part] if corrected else tile.pixels[part]

    diff = shared(a) - shared(b)
    if not np.isfinite(diff).any():
        return None
    long_axis = int(np.argmax(diff.shape))
    parts = [p for p in np.array_split(diff, segments, axis=long_axis) if np.isfinite(p).any()]
    medians = [np.nanmedian(p) for p in parts]
    return Seam((a.name, b.name), float(np.nanmedian(diff)), float(max(medians) - min(medians)))


def cutout_from_tiles(tiles: list[Tile], center: SkyCoord, size: u.Quantity) -> Cutout:
    """Square cutout centred on ``center``, taken from tiles that share a grid.

    Where tiles overlap, the first tile in the list is used, and later ones
    only fill pixels it doesn't have. Pixels no tile covers are NaN. If the
    tiles carry corrections, they are applied to the cutout, not to the tiles,
    and only if they make the worst seam smaller. If not, the cutout keeps the
    delivered pixels and says so in ``flags``.
    """
    if not tiles:
        raise ValueError("No tiles given")
    corrected = tiles[0].correction is not None
    if any((tile.correction is not None) != corrected for tile in tiles):
        raise ValueError("Either every tile needs a correction, or none")
    first = tiles[0].info
    for tile in tiles[1:]:
        if any(not np.allclose(tile.info[k], first[k], rtol=0, atol=1e-10)
               for k in _GRID_KEYS if k != "projection") or tile.info["projection"] != first["projection"]:
            raise ValueError(f"{tile.name} is on a different pixel grid from {tiles[0].name}; "
                             "joining them would need resampling")

    n = round((size / (first["pixel_scale_ref"] * u.deg)).to_value(u.dimensionless_unscaled))
    if n < 1:
        raise ValueError(f"Cutout size {size} is smaller than one pixel")
    cx, cy = _grid_wcs(first, 0, 0).world_to_pixel(center)
    left, bottom = round(float(cx)) - n // 2, round(float(cy)) - n // 2

    out = np.full((n, n), np.nan, dtype=np.float32)
    added = np.zeros((n, n), dtype=np.float32) if corrected else None
    know_edges = all(tile.edges is not None for tile in tiles)
    edges = np.zeros((n, n), dtype=bool)
    source_tile = np.full((n, n), -1)
    used = []
    for tile in tiles:
        ny, nx = tile.pixels.shape
        x0, x1 = max(left, tile.x0), min(left + n, tile.x0 + nx)
        y0, y1 = max(bottom, tile.y0), min(bottom + n, tile.y0 + ny)
        if x1 <= x0 or y1 <= y0:
            continue
        # "target" is a view into "out" (not a copy, unlike MATLAB), so filling it fills "out".
        target = out[y0 - bottom : y1 - bottom, x0 - left : x1 - left]
        source = tile.pixels[y0 - tile.y0 : y1 - tile.y0, x0 - tile.x0 : x1 - tile.x0]
        fill = np.isnan(target) & np.isfinite(source)
        if fill.any():
            target[fill] = source[fill]
            if corrected:
                amount = tile.correction[y0 - tile.y0 : y1 - tile.y0, x0 - tile.x0 : x1 - tile.x0]
                added[y0 - bottom : y1 - bottom, x0 - left : x1 - left][fill] = amount[fill]
            if know_edges:
                near = tile.edges[y0 - tile.y0 : y1 - tile.y0, x0 - tile.x0 : x1 - tile.x0]
                edges[y0 - bottom : y1 - bottom, x0 - left : x1 - left][fill] = near[fill]
            source_tile[y0 - bottom : y1 - bottom, x0 - left : x1 - left][fill] = len(used)
            used.append(tile)

    def seams(corrected: bool) -> list[Seam]:
        found = [_measure_seam(a, b, corrected) for i, a in enumerate(used) for b in used[i + 1 :]]
        return [s for s in found if s is not None]

    flags = []
    before = after = seams(False)
    if corrected:
        after = seams(True)
        worst = lambda found: max((abs(s.step) for s in found), default=0.0)  # noqa: E731
        if worst(after) > worst(before):
            flags.append(f"background correction rejected: worst seam would go from {worst(before):.5f} "
                         f"to {worst(after):.5f}")
            corrected, after, added = False, before, None
        else:
            out = out + added

    missing, n_negative = float(np.isnan(out).mean()), int((out < 0).sum())
    if missing > 0.001:
        flags.append(f"{missing:.1%} of pixels have no data")
    if n_negative:
        flags.append(f"{n_negative} negative pixels")
    if know_edges:
        for size in range(1, 11):  # mark 10 pixels either side of a join between tiles
            across = (source_tile[:, size:] != source_tile[:, :-size]) & (source_tile[:, size:] >= 0) & (source_tile[:, :-size] >= 0)
            down = (source_tile[size:] != source_tile[:-size]) & (source_tile[size:] >= 0) & (source_tile[:-size] >= 0)
            edges[:, size:] |= across
            edges[:, :-size] |= across
            edges[size:] |= down
            edges[:-size] |= down
        if edges.any():
            flags.append(f"{edges.mean():.0%} of pixels are near a detector or tile edge")
    return Cutout(
        pixels=out,
        wcs=_grid_wcs(first, left, bottom),
        tiles=[t.name for t in used],
        seams=after,
        missing_fraction=missing,
        n_negative=n_negative,
        correction=added,
        seams_before=before if corrected else None,
        edges=edges if know_edges else None,
        flags=flags,
    )


def make_cutout(
    target: str | SkyCoord,
    optical_element: str,
    size: u.Quantity,
    array: str = "data",
    cache_dir: str | Path | None = None,
    background: BackgroundSolution | None = None,
) -> Cutout:
    """Find the tiles around a target, load them, and return one joined cutout.

    ``target`` is a name MAST can resolve ("NGC 1316") or a SkyCoord. Each tile
    is a download of about 100 MB, so set ``cache_dir`` when repeating work.

    With ``background`` (from ``background.solve_field``, same filter), the steps
    between tiles are removed. Steps along detector edges inside tiles remain;
    ``edges`` in the result marks where they can be.
    """
    if background is not None and array != "data":
        raise ValueError('A background correction only makes sense for array="data"')
    center = target if isinstance(target, SkyCoord) else MastMissions(mission="roman").resolve_object(target)
    # A circle through the corners of the square catches every tile it touches.
    rows = find_skycell_coadds(center, optical_element, radius=size / np.sqrt(2) + 1 * u.arcsec)
    names = [str(n) for n in rows["fileSetName"]]
    if not names:
        raise ValueError(f"No {optical_element} mosaics cover {center.to_string('decimal')}")
    repeated = [k for k, n in Counter(parse_product_name(f"{n}_coadd.asdf")["skycell"] for n in names).items() if n > 1]
    if repeated:
        raise ValueError(f"More than one {optical_element} mosaic for skycell(s) {repeated}; "
                         "choose the tiles and call cutout_from_tiles")

    def load(name: str) -> Tile:
        tile = load_tile(name, array, cache_dir)
        context = load_tile(name, "context", cache_dir).pixels
        tile.edges = detector_edges(context)
        if background is not None:
            tile.correction = background.correction(name, context).astype(np.float32)
        return tile

    with ThreadPoolExecutor(max_workers=4) as pool:
        tiles = list(pool.map(load, names))
    return cutout_from_tiles(tiles, center, size)
