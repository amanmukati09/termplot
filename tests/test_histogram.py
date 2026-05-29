"""Tests for termplotx.histogram and binning."""

from __future__ import annotations

import random

import termplotx as tp
from termplotx._core.scale import histogram_bins


def test_empty_returns_empty():
    assert tp.histogram([]) == ""


def test_bins_count_matches_lines():
    data = [random.random() for _ in range(100)]
    out = tp.histogram(data, bins=7, color=False)
    assert len(out.splitlines()) == 7


def test_counts_sum_to_population():
    data = list(range(50))
    counts, edges = histogram_bins(data, bins=5)
    assert sum(counts) == 50
    assert len(edges) == len(counts) + 1


def test_edges_are_monotonic():
    counts, edges = histogram_bins([1, 2, 3, 4, 5], bins=4)
    assert all(edges[i] < edges[i + 1] for i in range(len(edges) - 1))


def test_single_value_data():
    counts, edges = histogram_bins([5, 5, 5], bins=3)
    assert sum(counts) == 3


def test_auto_bins_when_unspecified():
    out = tp.histogram(list(range(64)), color=False)
    assert out  # non-empty
    assert len(out.splitlines()) >= 1


def test_show_counts_toggle():
    out = tp.histogram([1, 2, 3, 4], bins=2, color=False, show_counts=True)
    assert any(ch.isdigit() for ch in out)
