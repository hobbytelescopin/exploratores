"""Colour pictures from three filters, in two versions, with the sky removed.

Concept and worked example: ``notebooks/learn/02_colour.ipynb``.

These are pictures for looking at, not measurements: the filter-to-colour choice
is ours, and brightness is compressed so faint and bright parts both show.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Sky:
    level: float  # image units
    noise: float  # scatter from pixel to pixel, image units
    slope: float  # how far a tilted plane through the blank sky rises across the image


def measure_sky(pixels: np.ndarray, block: int = 8) -> Sky:
    """Sky level, noise and slope, from the pixels that are left after masking sources.

    Works on blocks of pixels: anything clearly brighter than the blank sky is
    masked, step by step, until the answer settles. It needs some blank sky in
    the image; around a galaxy that fills the frame the level comes out too high.
    """
    ny, nx = (s // block for s in pixels.shape)
    blocks = pixels[: ny * block, : nx * block].reshape(ny, block, nx, block).transpose(0, 2, 1, 3)
    blocks = blocks.reshape(ny, nx, -1)
    good = np.isfinite(blocks).mean(axis=2) > 0.5
    if good.sum() < 20:
        raise ValueError("Too few pixels with data to measure the sky")
    image = np.full((ny, nx), np.nan)
    image[good] = np.nanmedian(blocks[good], axis=1)

    keep = good & (image <= np.nanpercentile(image, 60))  # start from the fainter part
    for _ in range(20):
        level = np.median(image[keep])
        # Scatter from the faint side only: sources can only add light.
        below = image[good & (image < level)]
        scatter = 1.4826 * np.median(level - below) if len(below) else 0.0
        new = good & (np.abs(image - level) <= 2.5 * scatter)
        if new.sum() < 10 or (new == keep).all():
            break
        keep = new
    gy, gx = np.mgrid[-0.5 : 0.5 : ny * 1j, -0.5 : 0.5 : nx * 1j]
    plane = np.stack([np.ones(keep.sum()), gx[keep], gy[keep]], axis=1)
    _, sx, sy = np.linalg.lstsq(plane, image[keep], rcond=None)[0]
    inside = blocks[keep]
    noise = 1.4826 * np.nanmedian(np.abs(inside - np.nanmedian(inside, axis=1, keepdims=True)))
    return Sky(float(level), float(noise), float(np.hypot(sx, sy)))


def composite(
    red: np.ndarray, green: np.ndarray, blue: np.ndarray, faint: float, bright: float, exaggerate: float = 1.5
) -> np.ndarray:
    """Join three sky-subtracted images into one colour picture, [y, x, 3], values 0 to 1.

    Brightness runs from 0 to ``bright`` on an asinh scale: roughly even steps
    below ``faint``, and logarithmic above, like decibels. The same curve is
    used for all three images together, so bright cores keep their colour.
    ``exaggerate`` above 1 stretches colour differences. Missing pixels are black.
    """
    if not red.shape == green.shape == blue.shape:
        raise ValueError(f"Shapes differ: {red.shape}, {green.shape}, {blue.shape}")
    if not 0 < faint < bright:
        raise ValueError("Need 0 < faint < bright")
    rgb = np.stack([red, green, blue], axis=-1).astype(float)
    missing = ~np.isfinite(rgb).all(axis=-1)
    rgb[missing] = 0
    light = np.clip(rgb.mean(axis=-1), 0, None)
    # Where there is almost no light the colour is only noise, so fade it to grey.
    ratio = np.clip(rgb + faint, 1e-9, None) / (light + faint)[..., None]
    tint = np.clip(ratio, 0, None) ** exaggerate
    tint /= tint.mean(axis=-1, keepdims=True)
    shown = np.clip(np.arcsinh(light / faint) / np.arcsinh(bright / faint), 0, 1)
    out = tint * shown[..., None]
    out /= np.maximum(out.max(axis=-1, keepdims=True), 1)  # too bright: dim it, keep the colour
    out[missing] = 0
    return out


def colour_pair(
    long: np.ndarray, middle: np.ndarray, short: np.ndarray, faint: float, bright: float, exaggerate: float = 1.5
) -> tuple[np.ndarray, np.ndarray]:
    """The standard picture, and a blue-yellow one that needs no red against green.

    ``long``, ``middle`` and ``short`` are the filters by wavelength. Standard:
    red, green, blue. Blue-yellow: long and middle together are yellow, so
    those two can no longer be told apart.
    """
    yellow = (long + middle) / 2
    return (composite(long, middle, short, faint, bright, exaggerate),
            composite(yellow, yellow, short, faint, bright, exaggerate))
