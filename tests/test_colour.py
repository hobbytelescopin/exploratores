"""Tests for exploratores.colour, on made-up images with known answers."""

import numpy as np
import pytest

from exploratores.colour import colour_pair, composite, measure_sky


def fake_sky(level=0.2, noise=0.01, slope=0.0, n=240, source=0.0):
    y, x = np.mgrid[:n, :n]
    image = level + np.random.default_rng(1).normal(0, noise, (n, n)) + slope * (x / (n - 1) - 0.5)
    return image + source * np.exp(-((x - n / 2) ** 2 + (y - n / 2) ** 2) / (2 * 20**2))


def test_sky_level_and_noise_with_a_galaxy_in_the_middle():
    sky = measure_sky(fake_sky(source=5.0))
    assert sky.level == pytest.approx(0.2, abs=0.001)
    assert sky.noise == pytest.approx(0.01, rel=0.1)


def test_sky_slope_is_found():
    assert measure_sky(fake_sky(slope=0.004)).slope == pytest.approx(0.004, rel=0.25)
    assert measure_sky(fake_sky()).slope < 0.001


def test_sky_ignores_missing_pixels_but_needs_some_data():
    image = fake_sky()
    image[:, :60] = np.nan
    assert measure_sky(image).level == pytest.approx(0.2, abs=0.001)
    with pytest.raises(ValueError):
        measure_sky(np.full((240, 240), np.nan))


def test_equal_light_is_grey_and_brighter_is_brighter():
    ramp = np.array([[0.0, 0.1, 1.0, 10.0]])
    rgb = composite(ramp, ramp, ramp, faint=0.05, bright=10)
    assert np.allclose(rgb[..., 0], rgb[..., 1]) and np.allclose(rgb[..., 1], rgb[..., 2])
    assert (np.diff(rgb[0, :, 0]) > 0).all()
    assert rgb[0, 0, 0] == 0 and rgb[0, -1, 0] == pytest.approx(1)


def test_colour_order_values_in_range_and_missing_is_black():
    red, other = np.array([[2.0, 500.0, np.nan]]), np.array([[1.0, 100.0, 1.0]])
    rgb = composite(red, other, other, faint=0.05, bright=10)
    assert rgb.min() >= 0 and rgb.max() <= 1
    assert (rgb[0, :2, 0] > rgb[0, :2, 2]).all()
    assert (rgb[0, 2] == 0).all()


def test_blue_yellow_never_separates_red_from_green():
    rng = np.random.default_rng(2)
    _, safe = colour_pair(*rng.random((3, 20, 20)), faint=0.05, bright=1)
    assert np.array_equal(safe[..., 0], safe[..., 1])


def test_bad_input_is_refused():
    a = np.ones((3, 3))
    with pytest.raises(ValueError):
        composite(a, a, np.ones((2, 2)), 0.1, 1)
    with pytest.raises(ValueError):
        composite(a, a, a, 1, 0.1)
