"""Tests for termplotx.sparkline."""

from __future__ import annotations

import termplotx as tp
from termplotx._core.symbols import BAR_VERTICAL, BAR_VERTICAL_ASCII

from .conftest import has_ansi


def test_empty_returns_empty_string():
    assert tp.sparkline([]) == ""


def test_length_matches_input(seq):
    out = tp.sparkline(seq, color=False, unicode=True)
    assert len(out) == len(seq)
    assert all(ch in BAR_VERTICAL for ch in out)


def test_min_and_max_glyphs_present(seq):
    out = tp.sparkline(seq, color=False, unicode=True)
    assert out[seq.index(max(seq))] == "█"
    assert out[seq.index(min(seq))] == "▁"


def test_flat_series_uses_mid_level():
    out = tp.sparkline([5, 5, 5, 5], color=False, unicode=True)
    assert len(set(out)) == 1  # all identical


def test_width_resamples():
    out = tp.sparkline(list(range(100)), width=10, color=False, unicode=True)
    assert len(out) == 10


def test_color_toggle(seq):
    assert not has_ansi(tp.sparkline(seq, color=False))
    assert has_ansi(tp.sparkline(seq, color=True))


def test_ascii_fallback(seq):
    out = tp.sparkline(seq, color=False, unicode=False)
    assert all(ch in BAR_VERTICAL_ASCII for ch in out)


def test_explicit_min_max_clamps():
    # Values above the declared max should clamp to the full block, not error.
    out = tp.sparkline([0, 5, 10], min=0, max=5, color=False, unicode=True)
    assert out[-1] == "█"


def test_accepts_numeric_strings():
    out = tp.sparkline(["1", "2", "3"], color=False, unicode=True)
    assert len(out) == 3
