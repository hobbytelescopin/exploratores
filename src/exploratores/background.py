"""Background levels of the exposures inside Roman L3 mosaics.

The archive matches exposures to each other separately for every tile, so one
exposure can get a different background level in each tile it touches. That is
what causes the brightness steps ("seams") between tiles. These functions read
those levels, find one common level per exposure, and work out what each pixel
was offset by. They only measure: no image is changed.

Findings and plan: ``docs/seams-plan.md``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from exploratores.access import open_coadd


@dataclass
class ExposureLevels:
    """The background level one tile assigned to each of its exposures."""

    tile: str
    exposures: list[str]  # L2 file names, in the order used by the context array
    levels: np.ndarray  # same units as the image


def read_exposure_levels(file_set_name: str) -> ExposureLevels:
    """Read the levels from a mosaic's header (about 5 MB transferred)."""
    with open_coadd(file_set_name) as model:
        table = model.meta.individual_image_meta
        return ExposureLevels(
            file_set_name,
            [str(name) for name in table["basic"]["filename"]],
            np.array(table["background"]["level"], dtype=float),
        )


def mean_level_map(context: np.ndarray, levels: np.ndarray) -> np.ndarray:
    """Average level of the exposures behind each pixel. NaN where there are none.

    ``context`` is the mosaic's array of that name, indexed [plane, y, x]. Each
    number is a set of 32 on/off switches (bits): bit k of plane p says whether
    exposure 32*p + k was used for that pixel. Every exposure counts equally,
    because the files don't store the weights they were combined with.
    """
    if len(levels) > 32 * context.shape[0]:
        raise ValueError(f"{len(levels)} levels, but the context array only covers {32 * context.shape[0]}")
    total = np.zeros(context.shape[1:])
    count = np.zeros(context.shape[1:], dtype=int)
    for k, level in enumerate(levels):
        used = (context[k // 32] >> np.uint32(k % 32)) & 1
        total += used * level
        count += used.astype(int)
    return np.where(count > 0, total / np.maximum(count, 1), np.nan)


def solve_common_levels(tiles: list[ExposureLevels]) -> tuple[dict[str, float], float]:
    """Find the one level per exposure that best agrees with every tile.

    Model: level in a tile = (common level of the exposure) + (constant for the
    tile). Solved by least squares, giving less weight to entries that fit
    badly. Only differences between exposures mean anything, so the answer is
    shifted to average zero.

    Returns the common levels and the median misfit, which says how well one
    level per exposure can describe the tiles.
    """
    names = sorted({e for tile in tiles for e in tile.exposures})
    index = {name: i for i, name in enumerate(names)}
    n = len(names)
    e = np.array([index[name] for tile in tiles for name in tile.exposures])
    t = n + np.array([i for i, tile in enumerate(tiles) for _ in tile.exposures])
    level = np.concatenate([tile.levels for tile in tiles])

    size = n + len(tiles)
    weight = np.ones(len(level))
    for _ in range(25):
        # Normal equations, (A'WA) x = A'Wy, built directly because A is almost all zeros.
        lhs, rhs = np.zeros((size, size)), np.zeros(size)
        for a, b in ((e, e), (t, t), (e, t), (t, e)):
            np.add.at(lhs, (a, b), weight)
        np.add.at(rhs, e, weight * level)
        np.add.at(rhs, t, weight * level)
        lhs[np.arange(n), np.arange(n)] += 1e-6  # tiny pull toward 0: fixes the free constant
        x = np.linalg.solve(lhs, rhs)
        misfit = level - x[e] - x[t]
        scale = 1.4826 * np.median(np.abs(misfit)) + 1e-9
        weight = 1 / np.sqrt(1 + (misfit / (1.5 * scale)) ** 2)

    common = x[:n] - x[:n].mean()
    return dict(zip(names, common.tolist())), float(np.median(np.abs(misfit)))
