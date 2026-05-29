"""Tests for termplotx.heatmap."""

from __future__ import annotations

import termplotx as tp
from termplotx._core.symbols import SHADES

from .conftest import has_ansi

MATRIX = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]


def test_empty_returns_empty():
    assert tp.heatmap([]) == ""


def test_no_color_uses_shade_glyphs():
    out = tp.heatmap(MATRIX, color=False, unicode=True, show_scale=False)
    assert any(ch in SHADES for ch in out)
    assert not has_ansi(out)


def test_color_uses_ansi_background():
    out = tp.heatmap(MATRIX, color=True, show_scale=False)
    assert has_ansi(out)


def test_row_count_matches_input():
    out = tp.heatmap(MATRIX, color=False, show_scale=False)
    assert len(out.splitlines()) == 3


def test_labels_render():
    out = tp.heatmap(
        MATRIX, row_labels=["r1", "r2", "r3"], col_labels=["a", "b", "c"], color=False
    )
    assert "r1" in out


def test_ragged_rows_are_padded():
    out = tp.heatmap([[1, 2, 3], [4]], color=False, show_scale=False)
    assert len(out.splitlines()) == 2
