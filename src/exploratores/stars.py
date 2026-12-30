"""Find saturated stars and the light they spread, so neither passes for a galaxy.

Concept and worked example: ``notebooks/learn/04_false_alarms.ipynb``.

*Saturated stars.* A pixel that fills up during an exposure is thrown away by
the archive's processing. The mosaic's ``context`` array says which exposures
reached each pixel, so a saturated star shows up as a small hole in the number
of exposures, surrounded by very bright pixels. No brightness limit is needed.

*Diffraction spikes.* Roman's mirror supports spread every star's light into 12
thin lines. Their directions turn with the telescope, and their brightness
depends on the filter, so both are measured from the saturated stars in the
data at hand. Nothing about them is stored as a constant.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import ndimage
from scipy.signal import find_peaks

N_SPIKES = 12  # a property of the telescope's structure, not of the calibration
_WING = (20, 30)  # pixels from the star; outside the saturated core, still very bright
_SKY = (150, 200)  # pixels from the star; the local background is measured here


@dataclass
class Star:
    x: float  # pixel position in the array it was found in
    y: float
    core_radius: float  # radius of the area that lost most of its exposures, pixels
    wing: float  # brightness 20 to 30 pixels out, sky removed: how bright the star is


def exposure_count(context: np.ndarray) -> np.ndarray:
    """How many exposures reached each pixel. ``context`` is [plane, y, x]."""
    return np.bitwise_count(context).sum(axis=0).astype(np.int16)


def _ring(pixels: np.ndarray, x: float, y: float, inner: float, outer: float) -> np.ndarray:
    """Pixel values between two distances from a point. May be empty near a corner."""
    x0, y0 = max(int(x - outer), 0), max(int(y - outer), 0)
    part = pixels[y0 : int(y + outer) + 2, x0 : int(x + outer) + 2]
    yy, xx = np.ogrid[y0 : y0 + part.shape[0], x0 : x0 + part.shape[1]]
    distance = np.hypot(yy - y, xx - x)
    values = part[(distance >= inner) & (distance < outer)]
    return values[np.isfinite(values)]


def wing_brightness(pixels: np.ndarray, x: float, y: float) -> float:
    """Brightness 20 to 30 pixels from a star, above the sky 150 to 200 pixels away."""
    wing, sky = _ring(pixels, x, y, *_WING), _ring(pixels, x, y, *_SKY)
    return float(np.median(wing) - np.median(sky)) if len(wing) and len(sky) else float("nan")


def saturated_stars(pixels: np.ndarray, context: np.ndarray, min_area: int = 5, block: int = 40) -> list[Star]:
    """Saturated stars in one tile, brightest first.

    Looks for patches where more than half of the exposures are missing compared
    with the surroundings, and keeps the ones with a rim over 50 times brighter
    than the sky. Patches without a bright rim are bad pixels or cosmic rays.
    The bright core of a big galaxy can saturate too and is reported the same way.
    """
    count = exposure_count(context)
    ny, nx = count.shape
    pad = ((0, -ny % block), (0, -nx % block))
    blocks = np.pad(count, pad, mode="edge")
    blocks = blocks.reshape(blocks.shape[0] // block, block, -1, block).transpose(0, 2, 1, 3)
    usual = np.median(blocks.reshape(*blocks.shape[:2], -1), axis=2)
    usual = np.repeat(np.repeat(usual, block, axis=0), block, axis=1)[:ny, :nx]

    labels, n = ndimage.label((count < usual / 2) & (usual >= 4))
    if n == 0:
        return []
    area = np.bincount(labels.ravel())
    sky = np.nanmedian(pixels[::7, ::7])
    found = []
    for i, box in enumerate(ndimage.find_objects(labels), start=1):
        if area[i] < min_area:
            continue
        yy, xx = np.nonzero(labels[box] == i)
        y, x = yy.mean() + box[0].start, xx.mean() + box[1].start
        radius = float(np.sqrt(area[i] / np.pi))
        rim = _ring(pixels, x, y, radius + 1, radius + 3)
        if len(rim) and np.median(rim) > 50 * sky:
            found.append(Star(float(x), float(y), radius, wing_brightness(pixels, x, y)))
    return sorted(found, key=lambda s: -np.nan_to_num(s.wing))


@dataclass
class SpikePattern:
    """The spikes of a star with ``wing`` = 1. Multiply by a star's wing to get its own."""

    angles: np.ndarray  # degrees from the +x axis towards +y, one per spike, ascending
    radius: np.ndarray  # pixels
    spike: np.ndarray  # brightness along a spike at each radius, sky removed
    gap: np.ndarray  # brightness between the spikes at each radius
    width: float  # full width of a spike at half its height, degrees
    n_stars: int

    def brightness(self, radius: np.ndarray, between: bool = False) -> np.ndarray:
        """Predicted brightness at any distance. Beyond the measured range it follows a power law."""
        values = np.maximum(self.gap if between else self.spike, 1e-9)
        # Spikes have bright and dark stretches. Don't trust the dark ones: use the envelope.
        values = np.maximum.accumulate(values[::-1])[::-1]
        far = self.radius > self.radius[-1] / 2
        slope, level = np.polyfit(np.log(self.radius[far]), np.log(values[far]), 1)
        radius = np.maximum(np.asarray(radius, dtype=float), self.radius[0])
        beyond = np.exp(level + slope * np.log(radius))
        return np.where(radius <= self.radius[-1], np.interp(radius, self.radius, values), beyond)


def _unwrap(pixels: np.ndarray, x: float, y: float, radius: np.ndarray, angle: np.ndarray) -> np.ndarray:
    """Image around a point as [radius, angle], so that spikes become straight columns."""
    r, a = np.meshgrid(radius, np.radians(angle), indexing="ij")
    where = [y + r * np.sin(a), x + r * np.cos(a)]
    return ndimage.map_coordinates(pixels, where, order=1, mode="constant", cval=np.nan)


def measure_spikes(stars: list[tuple[np.ndarray, Star]], reach: float = 400) -> SpikePattern:
    """Measure spike directions and brightness from saturated stars.

    ``stars`` holds (pixels of the tile, star) pairs. All must come from the same
    filter and the same telescope roll. The median over stars removes the
    galaxies and stars that happen to lie nearby, so use five or more if you can.
    Raises ValueError if the 12 spikes don't stand out.
    """
    angle, radius = np.arange(0, 360, 0.5), np.arange(12, reach, 2.0)
    maps = []
    for pixels, star in stars:
        flat = _unwrap(pixels, star.x, star.y, radius, angle)
        if np.isfinite(flat).mean() > 0.8 and star.wing > 0:
            # The halo still reaches 200 pixels, so take the sky from the far end.
            sky = np.nanmedian(flat[radius > reach - 50])
            maps.append((flat - sky) / star.wing)
    if not maps:
        raise ValueError("No star is far enough from the tile edge to measure spikes")
    flat = np.nanmedian(np.array(maps), axis=0)

    # Average the shape over distances where the spikes are thin and bright.
    use = (radius > 90) & (radius < 300)
    level = np.nanmedian(flat[use], axis=1, keepdims=True)
    profile = np.nanmedian(flat[use] / np.where(level > 0, level, np.nan), axis=0)
    smooth = ndimage.uniform_filter1d(profile, 3, mode="wrap")
    wrapped = np.concatenate([smooth, smooth[:40]])  # so a spike near 0 degrees isn't cut in two
    peaks, info = find_peaks(wrapped, height=2, distance=20, prominence=1)
    best = {}
    for p, height in zip(peaks, info["peak_heights"]):
        best[int(p) % len(angle)] = height
    peaks = np.array(sorted(sorted(best, key=best.get)[-N_SPIKES:]))
    if len(peaks) != N_SPIKES:
        raise ValueError(f"Expected {N_SPIKES} spikes, found {len(peaks)} from {len(maps)} star(s)")

    fine = []
    for p in peaks:  # centre of light, better than the half-degree steps
        near = np.arange(p - 4, p + 5)
        weight = np.clip(profile[near % len(angle)] - 1, 0, None)
        fine.append(float((near * weight).sum() / weight.sum() * 0.5) % 360)
    angles = np.sort(fine)
    # Width at half height, from the average spike.
    shape = np.mean([profile[np.arange(p - 20, p + 21) % len(angle)] for p in peaks], axis=0)
    base = np.median(shape)
    width = float((shape - base > (shape.max() - base) / 2).sum() * 0.5)
    spike = np.nanmedian(np.nanmax([flat[:, (peaks + k) % len(angle)] for k in (-1, 0, 1)], axis=0), axis=1)
    middle = (angles + np.diff(angles, append=angles[0] + 360) / 2) % 360
    gap = np.nanmedian(flat[:, np.round(middle * 2).astype(int) % len(angle)], axis=1)
    return SpikePattern(angles, radius, spike, gap, width, len(maps))


def count_spikes(pixels: np.ndarray, x: float, y: float, pattern: SpikePattern,
                 band: tuple[float, float] = (40, 66), rotate: float = 0) -> int:
    """How many of the 12 spikes show up around a point: about 12 for a star, about 3 for a galaxy.

    A spike counts if it is brighter than the gap on either side of it, so by
    chance one in three would. ``STAR_SPIKES`` or more means the light comes
    from a point: a star, or a galaxy core too small to resolve. ``rotate`` turns
    the pattern by some degrees; 17 falls between the spikes and is the control.
    """
    radius = np.arange(*band, 2.0)
    spikes = pattern.angles + rotate
    gaps = spikes + np.diff(spikes, append=spikes[0] + 360) / 2

    def along(angles: np.ndarray) -> np.ndarray:
        three = [_unwrap(pixels, x, y, radius, angles + k) for k in (-1, 0, 1)]
        return np.nan_to_num(np.median(np.max(three, axis=0), axis=0), nan=-np.inf)

    on, off = along(spikes), along(gaps)
    return int((on > np.maximum(off, np.roll(off, 1))).sum())


STAR_SPIKES = 10  # out of 12


def star_flag(pixels: np.ndarray, x: float, y: float, stars: list[Star], pattern: SpikePattern,
              search: float = 40) -> str | None:
    """Plain-language warning if a catalog object looks like a star, or None.

    The catalog's centre can be tens of pixels off for a saturated star, so this
    first looks for one within ``search`` pixels. A round galaxy with a bright,
    unresolved centre also shows spikes, so treat the flag as "look at it", not
    as a reason to throw the object away.
    """
    for star in stars:
        if np.hypot(star.x - x, star.y - y) < search:
            return f"saturated star or galaxy core {np.hypot(star.x - x, star.y - y):.0f} pixels from the centre"
    n = count_spikes(pixels, x, y, pattern)
    if n >= STAR_SPIKES:
        return f"{n} of {N_SPIKES} star spikes: a star, or a galaxy with a starlike centre"
    return None


def spike_mask(shape: tuple[int, int], stars: list[Star], pattern: SpikePattern, limit: float,
               core: float = 40, max_reach: float = 3000) -> np.ndarray:
    """Mask of pixels where a star's spikes should be brighter than ``limit``.

    ``limit`` is in image units; the pixel noise is a sensible choice. Also
    covers a disc of ``core`` pixels around each star. Stars may lie outside the
    array, so give the stars of neighbouring tiles as well: spikes cross tile
    edges. Use ``artifacts.edge_overlap`` to test whether a feature sits on one.
    """
    ny, nx = shape
    mask = np.zeros(shape, dtype=bool)
    steps = np.arange(core, max_reach, 1.0)
    for star in stars:
        if not np.isfinite(star.wing) or star.wing <= 0:
            continue
        bright = np.flatnonzero(pattern.brightness(steps) * star.wing > limit)
        reach = steps[bright[-1]] if len(bright) else core
        x0, x1 = max(int(star.x - reach), 0), min(int(star.x + reach) + 2, nx)
        y0, y1 = max(int(star.y - reach), 0), min(int(star.y + reach) + 2, ny)
        if x1 <= x0 or y1 <= y0:
            continue
        dy, dx = np.ogrid[y0 - star.y : y1 - star.y, x0 - star.x : x1 - star.x]
        dy, dx = dy[: y1 - y0], dx[:, : x1 - x0]
        distance = np.hypot(dx, dy)
        near = distance < core
        for a in np.radians(pattern.angles):
            forward = dx * np.cos(a) + dy * np.sin(a)
            sideways = np.abs(dy * np.cos(a) - dx * np.sin(a))
            half = np.maximum(3, np.radians(pattern.width) * forward)
            near |= (forward > 0) & (distance < reach) & (sideways < half)
        mask[y0:y1, x0:x1] |= near
    return mask
