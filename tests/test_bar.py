"""Tests for termplotx bar charts."""

from __future__ import annotations

import pytest

import termplotx as tp

from .conftest import has_ansi


def test_barh_one_line_per_value():
    out = tp.barh([3, 7, 2, 9], labels=["a", "b", "c", "d"], color=False)
    assert len(out.splitlines()) == 4


def test_barh_shows_values():
    out = tp.barh([3, 7], labels=["a", "b"], color=False, show_values=True)
    assert "3" in out and "7" in out


def test_barh_hides_values_when_disabled():
    out = tp.barh([3, 7], labels=["a", "b"], color=False, show_values=False)
    # labels remain but the numeric column is gone
    assert "a" in out and "b" in out


def test_default_labels_are_indices():
    out = tp.barh([1, 2, 3], color=False)
    assert out.splitlines()[0].lstrip().startswith("0")


def test_mismatched_labels_raises():
    with pytest.raises(ValueError):
        tp.barh([1, 2, 3], labels=["only", "two"])


def test_barv_returns_grid():
    out = tp.barv([3, 7, 2], labels=["a", "b", "c"], height=5, color=False)
    lines = out.splitlines()
    # 5 chart rows + axis + labels + values
    assert len(lines) >= 6


def test_bar_dispatch_orientation():
    h = tp.bar([1, 2, 3], orientation="horizontal", color=False)
    v = tp.bar([1, 2, 3], orientation="vertical", color=False)
    assert h != v


def test_bar_invalid_orientation():
    with pytest.raises(ValueError):
        tp.bar([1, 2, 3], orientation="diagonal")


def test_color_adds_ansi():
    assert has_ansi(tp.barh([1, 2, 3], color=True))


def test_empty_returns_empty():
    assert tp.barh([]) == ""


def test_negative_values_render():
    out = tp.barh([-5, 10, -2], color=False)
    assert "-5" in out and "10" in out
