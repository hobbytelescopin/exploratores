"""Tests for exploratores.stars, on made-up images where the answer is known."""

import numpy as np
import pytest

from exploratores.artifacts import edge_overlap
from exploratores.stars import STAR_SPIKES, Star, count_spikes, measure_spikes, saturated_stars, spike_mask, star_flag

ANGLES = np.array([13.0, 51, 76, 110, 135, 169, 193, 231, 256, 290, 315, 349])


def fake_star(angles=ANGLES, n=1000, brightness=10.0, seed=0, center=None):
    """Sky, a round halo and one thin line per angle, fading with distance."""
    rng = np.random.default_rng(seed)
    cx, cy = center or (n // 2, n // 2)
    y, x = np.mgrid[:n, :n].astype(float)
    dx, dy = x - cx, y - cy
    r = np.maximum(np.hypot(dx, dy), 3)
    image = 0.2 + brightness * (25 / r) ** 3
    for a in np.radians(angles):
        ahead, aside = dx * np.cos(a) + dy * np.sin(a), dy * np.cos(a) - dx * np.sin(a)
        image += (ahead > 0) * brightness * 0.6 * (25 / r) ** 2 * np.exp(-0.5 * (aside / (1.5 + 0.01 * r)) ** 2)
    return (image + rng.normal(0, 0.005, (n, n))).astype(np.float32)


def full_context(n=1000, exposures=10):
    return np.full((1, n, n), 2**exposures - 1, dtype=np.uint32)


def test_saturated_star_is_found_and_other_holes_are_not():
    image, context = fake_star(), full_context()
    y, x = np.mgrid[:1000, :1000]
    context[0][np.hypot(x - 500, y - 500) < 4] = 0  # every exposure lost at the star's core
    context[0][np.hypot(x - 200, y - 800) < 4] = 0  # the same hole on blank sky: bad pixels
    context[0, 100:116, 100:116] = 2**8 - 1  # a guide window: a few exposures lost
    stars = saturated_stars(image, context)
    assert len(stars) == 1
    assert (stars[0].x, stars[0].y) == (pytest.approx(500, abs=0.5), pytest.approx(500, abs=0.5))
    assert 3 < stars[0].core_radius < 5


def test_no_stars_in_blank_sky():
    assert saturated_stars(np.full((1000, 1000), 0.2, np.float32), full_context()) == []


def pattern_and_star():
    image = fake_star()
    star = Star(500, 500, 4, 8.0)
    return measure_spikes([(image, star)]), image, star


def test_spike_directions_are_recovered():
    pattern, _, _ = pattern_and_star()
    assert np.allclose(pattern.angles, ANGLES, atol=0.5)


def test_measuring_spikes_fails_loudly_without_twelve():
    with pytest.raises(ValueError, match="Expected 12 spikes, found 4"):
        measure_spikes([(fake_star(angles=ANGLES[::3]), Star(500, 500, 4, 8.0))])


def test_spike_count_separates_a_star_from_an_edge_on_galaxy():
    pattern, _, _ = pattern_and_star()
    fainter = fake_star(brightness=1.0, seed=5, center=(420, 560))
    assert count_spikes(fainter, 420, 560, pattern) == 12
    assert count_spikes(fainter, 420, 560, pattern, rotate=17) < STAR_SPIKES
    y, x = np.mgrid[:1000, :1000] - 500.0
    a = np.radians(51)  # as unlucky as it gets: the disc points along a spike
    along, across = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a)
    galaxy = 0.2 + 5 * np.exp(-np.hypot(along / 25, across / 5))
    galaxy += np.random.default_rng(1).normal(0, 0.005, galaxy.shape)
    assert count_spikes(galaxy, 500, 500, pattern) < STAR_SPIKES


def test_mask_covers_a_streak_on_a_spike_but_not_one_between():
    pattern, image, star = pattern_and_star()
    mask = spike_mask(image.shape, [star], pattern, limit=0.005)

    def streak(angle):
        feature = np.zeros(image.shape, dtype=bool)
        r = np.arange(150, 200)
        feature[np.round(500 + r * np.sin(np.radians(angle))).astype(int),
                np.round(500 + r * np.cos(np.radians(angle))).astype(int)] = True
        return feature

    on, chance = edge_overlap(streak(51), mask)
    assert on > 0.95 and chance < 0.2
    assert edge_overlap(streak(32), mask)[0] == 0


def test_spikes_reach_in_from_a_star_outside_the_image():
    pattern, _, _ = pattern_and_star()
    mask = spike_mask((300, 300), [Star(-100, 150, 4, 8.0)], pattern, limit=0.005)
    assert mask.any()
    assert not spike_mask((300, 300), [Star(-100, 150, 4, 1e-6)], pattern, limit=0.005).any()


def test_star_flag_copes_with_a_badly_placed_catalog_centre():
    pattern, image, star = pattern_and_star()
    assert "saturated" in star_flag(image, 520, 515, [star], pattern)
    assert "12 of 12" in star_flag(image, 500, 500, [], pattern)
    assert star_flag(image, 200, 800, [star], pattern) is None
