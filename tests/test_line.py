"""Tests for termplotx.line."""

from __future__ import annotations

import math

import termplotx as tp


def _wave(n=40):
    return [math.sin(i / 5) for i in range(n)]


def test_empty_returns_empty():
    assert tp.line([]) == ""


def test_single_series_has_axis():
    out = tp.line(_wave(), color=False, unicode=True, width=40, height=10)
    assert "│" in out or "┤" in out
    assert "└" in out  # bottom-left corner of the frame


def test_title_is_rendered():
    out = tp.line(_wave(), title="my sine", color=False, width=30, height=6)
    assert "my sine" in out


def test_multi_series_legend():
    out = tp.line(
        [_wave(), [math.cos(i / 5) for i in range(40)]],
        labels=["sin", "cos"],
        color=False,
        width=30,
        height=6,
    )
    assert "sin" in out and "cos" in out


def test_fixed_y_range_runs():
    out = tp.line(_wave(), y_min=-2, y_max=2, color=False, width=30, height=6)
    assert "2" in out  # axis label reflects the forced range


def test_single_point_does_not_crash():
    out = tp.line([42], color=False, width=20, height=5)
    assert isinstance(out, str) and out


def test_x_values_accepted():
    out = tp.line([0, 1, 4, 9], x=[10, 20, 30, 40], color=False, width=30, height=6)
    assert "10" in out and "40" in out


def test_ascii_mode_has_no_braille():
    out = tp.line(_wave(), color=False, unicode=False, width=30, height=6)
    assert "⠀" not in out  # no braille blank
