"""Tests for termplotx.scatter."""

from __future__ import annotations

import pytest

import termplotx as tp


def test_empty_returns_empty():
    assert tp.scatter([], []) == ""


def test_mismatched_lengths_raise():
    with pytest.raises(ValueError):
        tp.scatter([1, 2, 3], [1, 2])


def test_returns_framed_plot():
    out = tp.scatter(list(range(10)), [x * x for x in range(10)], color=False, width=30, height=8)
    assert "└" in out
    assert "│" in out or "┤" in out


def test_title_present():
    out = tp.scatter([1, 2], [3, 4], title="xy", color=False, width=20, height=5)
    assert "xy" in out


def test_axis_labels_reflect_data():
    out = tp.scatter([0, 100], [0, 50], color=False, width=30, height=6)
    assert "100" in out
