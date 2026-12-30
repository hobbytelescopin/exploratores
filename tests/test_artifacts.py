"""Tests for exploratores.artifacts and exploratores.qc."""

import numpy as np
import pytest

from exploratores.artifacts import detector_edges, edge_overlap, measure_edge_steps
from exploratores.qc import append_record


def fake_stack(jump, noise=0.002, n=2000, seed=0):
    """Blank sky covered by 12 exposures, each one off by a random amount of size ``jump``."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:n, :n]
    total, count = np.zeros((n, n)), np.zeros((n, n))
    context = np.zeros((1, n, n), dtype=np.uint32)
    for k in range(12):
        if k < 4:
            inside = np.ones((n, n), dtype=bool)
        else:
            a, b = rng.integers(300, 1700, 2)
            inside = (x * [1, -1][k % 2] > a * [1, -1][k % 2]) & (y > b - 900)
        context[0] |= inside.astype(np.uint32) << np.uint32(k)
        total += inside * rng.normal(0, jump)
        count += inside
    sky = 0.2 + 1e-5 * x
    return (sky + total / count + rng.normal(0, noise, (n, n))).astype(np.float32), context


def test_edges_are_marked_where_an_exposure_ends():
    context = np.ones((1, 200, 200), dtype=np.uint32)
    context[0, :, 100:] |= 2
    context[0, 50, 30] = 0  # one rejected pixel is not an edge
    mask = detector_edges(context, margin=10)
    assert mask[:, 90:110].all()
    assert not mask[:, :85].any() and not mask[:, 115:].any()


def test_edge_meter_finds_jumps_and_reads_near_zero_without_them():
    none = measure_edge_steps(*fake_stack(jump=0))
    some = measure_edge_steps(*fake_stack(jump=0.02))
    assert none.excess < 0.0001
    assert some.excess > 10 * max(none.excess, 0.00005)


def test_edge_overlap_tells_an_edge_from_a_blob():
    edges = np.zeros((100, 100), dtype=bool)
    edges[:, 48:52] = True
    line, blob = np.zeros_like(edges), np.zeros_like(edges)
    line[20:80, 49:51] = True
    blob[10:30, 10:30] = True
    assert edge_overlap(line, edges) == (1.0, pytest.approx(0.04))
    assert edge_overlap(blob, edges)[0] == 0
    with pytest.raises(ValueError):
        edge_overlap(np.zeros_like(edges), edges)


def test_history_skips_repeats_and_keeps_new_versions(tmp_path):
    path = tmp_path / "history.csv"
    first = {"tile": "t", "file_made": "2026-12-05", "calibration": "1.2.0", "references": "roman_0104.pmap", "edge_jump": 0.001}
    assert append_record(path, first)
    assert not append_record(path, first)
    assert append_record(path, {**first, "calibration": "1.3.0", "edge_jump": 0.0004})
    assert len(path.read_text().splitlines()) == 3


def test_bright_star_check():
    from exploratores.artifacts import looks_like_bright_star
    galaxy = np.full((73, 73), 100.0)
    assert not looks_like_bright_star(galaxy)
    galaxy[0, 0] = np.nan  # missing data at the rim says nothing about the core
    assert not looks_like_bright_star(galaxy)
    hole = galaxy.copy()
    hole[36, 36] = np.nan
    assert looks_like_bright_star(hole)
    peak = galaxy.copy()
    peak[36, 36] = 2000
    assert looks_like_bright_star(peak)
    with pytest.raises(ValueError):
        looks_like_bright_star(np.full((5, 5), np.nan))
