"""Find Roman WFI products in the MAST archive and stream them without downloading.

Three functions:

- ``parse_product_name``: split a Roman L3/L4 file name into its parts.
- ``find_skycell_coadds``: ask MAST which L3 skycell mosaics cover a sky position.
- ``open_coadd``: open one L3 mosaic straight from the archive (lazy, no download).

Data notes and the facts these rely on: ``docs/roman-data-notes.md``.
"""

from __future__ import annotations

import re

import astropy.units as u
import roman_datamodels as rdm
from astropy.coordinates import SkyCoord
from astropy.table import Table
from astroquery.mast import MastMissions

# L3/L4 file names look like
#   r01060_p_v01001001003001_052m38x64y60_f158_coadd.asdf
#   r<program>_<p | r1>_<subset>_<skycell>_<filter>_<suffix>.<ext>
# Source: https://roman-docs.stsci.edu/data-handbook/wfi-data-levels-and-products
# The filter part is optional because L4 data-release products omit it.
_PRODUCT_NAME = re.compile(
    r"^r(?P<program>\d{5})"
    r"_(?P<stage>p|r\d+)"
    r"_(?P<subset>[a-z0-9]+)"
    r"_(?P<skycell>\d+[pm]\d+x\d+y\d+)"  # e.g. 052m38x64y60 or 10m6x2y50
    r"(?:_(?P<filter>f\d{3}))?"
    r"_(?P<suffix>[a-z]+)"
    r"\.(?P<ext>[a-z]+)$"
)


def parse_product_name(filename: str) -> dict:
    """Split a Roman L3/L4 product file name into its parts.

    Example
    -------
    >>> parse_product_name("r01060_p_v01001001003001_052m38x64y60_f158_coadd.asdf")["filter"]
    'F158'

    Returns a dict with keys: program (int), stage ('prompt' or the release
    tag, e.g. 'r1'), subset, skycell, filter ('F158' or None), suffix
    ('coadd', 'cat', 'segm', ...) and ext ('asdf', 'parquet', ...).

    Raises ValueError if the name does not follow the L3/L4 pattern.
    """
    match = _PRODUCT_NAME.match(filename)
    if match is None:
        raise ValueError(f"Not a Roman L3/L4 product name: {filename!r}")
    parts = match.groupdict()
    parts["program"] = int(parts["program"])
    parts["stage"] = "prompt" if parts["stage"] == "p" else parts["stage"]
    parts["filter"] = parts["filter"].upper() if parts["filter"] else None
    return parts


def find_skycell_coadds(
    target: str | SkyCoord,
    optical_element: str | None = None,
    radius: u.Quantity = 0.1 * u.deg,
) -> Table:
    """List the L3 skycell mosaics that MAST has near a sky position.

    Parameters
    ----------
    target
        An object name MAST can resolve (e.g. "NGC 1316") or a SkyCoord.
    optical_element
        Keep only this filter, e.g. "F158". None keeps all filters.
    radius
        Search radius around the target.

    Returns
    -------
    An astropy Table, one row per mosaic (skycell + filter), sorted by the
    distance from the target to the mosaic centre (column ``sep_arcmin``).
    Metadata only: nothing is downloaded.
    """
    missions = MastMissions(mission="roman")
    coord = target if isinstance(target, SkyCoord) else missions.resolve_object(target)

    columns = ["fileSetName", "dataset_category", "program", "optical_element",
               "skycell_name", "max_exposure_time", "access", "ra", "dec"]
    rows = missions.query_region(coord, radius=radius, select_cols=columns, limit=5000)

    # Each row is one dataset. "skycell" rows are L3 mosaics; "detector" rows
    # are single exposures. (Don't filter on productLevel: it holds a list
    # such as "3, 4", not a single number.)
    rows = rows[rows["dataset_category"].astype(str) == "skycell"]
    if optical_element is not None:
        rows = rows[rows["optical_element"].astype(str) == optical_element.upper()]

    centres = SkyCoord(rows["ra"], rows["dec"], unit="deg")
    rows["sep_arcmin"] = centres.separation(coord).arcmin
    rows.sort("sep_arcmin")
    return rows


def open_coadd(file_set_name: str):
    """Open one L3 skycell mosaic straight from the MAST archive.

    ``file_set_name`` is the ``fileSetName`` column from
    ``find_skycell_coadds`` (the file name without ``_coadd.asdf``), or the
    full file name.

    The file is opened lazily: opening a 500 MB mosaic and reading its metadata
    transfers about 5 MB. Pixels are only fetched when you use them, but each
    array is compressed as a whole, so touching even one pixel of ``data``
    fetches the entire array (about 100 MB). Load an array once and reuse it.

    Returns a roman_datamodels MosaicModel. Use it in a ``with`` block, or
    call ``.close()`` when done, to release the network connection.
    """
    filename = file_set_name if file_set_name.endswith(".asdf") else f"{file_set_name}_coadd.asdf"
    parse_product_name(filename)  # fail early, with a clear message, on a bad name
    asdf_file = MastMissions(mission="roman").get_product(filename)
    return rdm.open(asdf_file)
