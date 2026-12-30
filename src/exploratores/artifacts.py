"""Find and measure processing artifacts, so they are not mistaken for features.

Detector edges: a mosaic is a stack of exposures, and brightness can jump along
the outline of each one. We don't correct those jumps. We mark where they can
be, so anything lying along an edge is treated as suspect, and we measure how
big they are, so we can watch whether newer calibrations shrink them.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

_BLOCK = 10  # pixels; small gaps from rejected pixels are ignored at this scale


def exposure_footprints(context: np.ndarray, block: int = _BLOCK) -> np.ndarray:
    """Outline of every exposure, as an on/off map per exposure, [exposure, y, x].

    Each map pixel covers ``block`` x ``block`` image pixels and is on if the
    exposure contributed to more than half of them.
    """
    _, ny, nx = context.shape
    ny, nx = ny // block * block, nx // block * block
    step = 2 if block % 2 == 0 else 1  # every second pixel is plenty, and 4 times faster
    size = block // step
    maps = []
    for plane in context[:, :ny:step, :nx:step]:
        for k in range(32):
            on = (plane & np.uint32(1 << k)) != 0
            if on.any():
                maps.append(on.reshape(ny // block, size, nx // block, size).mean(axis=(1, 3)) > 0.5)
    return np.array(maps) if maps else np.zeros((0, ny // block, nx // block), dtype=bool)


def detector_edges(context: np.ndarray, margin: int = 10) -> np.ndarray:
    """Mask of pixels within about ``margin`` pixels of any exposure's outline."""
    _, ny, nx = context.shape
    maps = exposure_footprints(context)
    near = np.zeros(maps.shape[1:], dtype=bool)
    # An edge lies wherever a map differs from its neighbour above or beside it.
    down = (maps[:, 1:] != maps[:, :-1]).any(axis=0)
    across = (maps[:, :, 1:] != maps[:, :, :-1]).any(axis=0)
    near[1:] |= down
    near[:-1] |= down
    near[:, 1:] |= across
    near[:, :-1] |= across
    for _ in range(max(0, round(margin / _BLOCK) - 1)):  # widen one block at a time
        wide = near.copy()
        wide[1:] |= near[:-1]
        wide[:-1] |= near[1:]
        wide[:, 1:] |= near[:, :-1]
        wide[:, :-1] |= near[:, 1:]
        near = wide
    full = np.repeat(np.repeat(near, _BLOCK, axis=0), _BLOCK, axis=1)
    return np.pad(full, ((0, ny - full.shape[0]), (0, nx - full.shape[1])), mode="edge")


@dataclass
class EdgeSteps:
    """How much brightness jumps at detector edges, and at places with no edge."""

    typical: float  # RMS jump along exposure outlines, image units
    control: float  # the same measurement with the outlines moved to wrong places
    n_edges: int
    n_control: int

    @property
    def excess(self) -> float:
        """The jump not explained by noise or real structure. 0 if none is seen."""
        return float(np.sqrt(max(self.typical**2 - self.control**2, 0)))


def measure_edge_steps(pixels: np.ndarray, context: np.ndarray, block: int = 20) -> EdgeSteps:
    """Measure the jump across every exposure outline in a tile.

    Works on tiles that are mostly blank sky: a bright galaxy's own slope would
    swamp the jumps. Stars and small galaxies are masked, and a smooth surface
    is removed first. The control repeats the measurement with the outlines
    shifted, so it contains the same noise and structure but no true edges.
    """
    maps = exposure_footprints(context, block)
    ny, nx = maps.shape[1:]
    blocks = pixels[: ny * block, : nx * block].reshape(ny, block, nx, block).transpose(0, 2, 1, 3)
    image = np.nanmedian(blocks.reshape(ny, nx, -1), axis=2).astype(float)
    image[maps.sum(axis=0) < 3] = np.nan

    gy, gx = np.mgrid[-1 : 1 : ny * 1j, -1 : 1 : nx * 1j]
    surface = np.stack([gx**i * gy**j for i in range(4) for j in range(4 - i)], axis=-1)
    keep = np.isfinite(image)
    for _ in range(10):
        fit = np.linalg.lstsq(surface[keep], image[keep], rcond=None)[0]
        rest = image - surface @ fit
        noise = 1.4826 * np.nanmedian(np.abs(rest[keep]))
        keep = np.abs(rest) < 3 * noise
    rest[~keep] = np.nan

    def jumps(dy: int, dx: int) -> list[float]:
        found = []
        for footprint in maps:
            # Compare strips 2 to 5 blocks either side of each outline, one side at a time.
            for axis in (0, 1):
                f = np.moveaxis(footprint, axis, 0).astype(int)
                r = np.moveaxis(np.roll(rest, (-dy, -dx), axis=(0, 1)), axis, 0)
                for sign in (1, -1):
                    row, col = np.nonzero(np.diff(f, axis=0) == sign)
                    ok = (row >= 5) & (row < f.shape[0] - 6)
                    row, col = row[ok], col[ok]
                    if len(row) < 40:
                        continue
                    after = np.array([r[row + k, col] for k in range(3, 6)])
                    before = np.array([r[row - k, col] for k in range(2, 5)])
                    if np.isfinite(after).sum() > 80 and np.isfinite(before).sum() > 80:
                        found.append(float(np.nanmedian(after) - np.nanmedian(before)))
        return found

    real = np.array(jumps(0, 0))
    shifts = [(17, 0), (-17, 0), (0, 17), (0, -17), (31, 13), (-31, -13), (13, -31), (-13, 31)]
    fake = np.array([j for shift in shifts for j in jumps(*shift)])
    rms = lambda v: float(np.sqrt(np.mean(v**2))) if len(v) else float("nan")  # noqa: E731
    return EdgeSteps(rms(real), rms(fake), len(real), len(fake))


def edge_overlap(feature: np.ndarray, edges: np.ndarray) -> tuple[float, float]:
    """Does a feature lie along the edges more than chance would explain?

    Both inputs are on/off masks of the same shape. Returns the fraction of the
    feature that sits on an edge, and the fraction of the whole image that is
    edge, which is what a randomly placed feature would show. A feature with
    much more overlap than chance should be treated as an artifact.
    """
    if feature.shape != edges.shape:
        raise ValueError(f"Shapes differ: {feature.shape} and {edges.shape}")
    if not feature.any():
        raise ValueError("The feature mask is empty")
    return float(edges[feature].mean()), float(edges.mean())


def looks_like_bright_star(stamp: np.ndarray, peak_limit: float = 500.0) -> bool:
    """Is this bright, compact object probably a saturated star posing as a galaxy?

    ``stamp`` is a small F158 image (about 4 arcsec across, MJy/sr) centred on
    the object. Bright stars either overload the detector, which leaves pixels
    without data in the core, or reach a peak far above any galaxy's.

    Checked by eye on the 60 brightest objects around Fornax A: all 10 stars
    caught, none of the 50 galaxies. The limit was chosen on those same 60 (highest
    galaxy peak 119, lowest star peak 1089), so it is untested elsewhere. A
    galaxy with missing pixels in its core for another reason would be misjudged.
    """
    if np.isnan(stamp).all():
        raise ValueError("The stamp has no data")
    middle = tuple(slice(n // 3, n - n // 3) for n in stamp.shape)
    return bool(np.isnan(stamp[middle]).any() or np.nanmax(stamp) > peak_limit)
