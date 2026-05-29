"""Tests for the live (in-place) chart updater."""

from __future__ import annotations

import io

from termplotx._charts.live import LiveChart, live
from termplotx._core.terminal import CURSOR_HIDE, CURSOR_SHOW


def test_update_writes_lines():
    buf = io.StringIO()
    with LiveChart(stream=buf, hide_cursor=False) as chart:
        chart.update("line1\nline2")
    out = buf.getvalue()
    assert "line1" in out and "line2" in out


def test_second_update_moves_cursor_up():
    buf = io.StringIO()
    with LiveChart(stream=buf, hide_cursor=False) as chart:
        chart.update("a\nb")
        chart.update("c\nd")
    out = buf.getvalue()
    assert "\x1b[2A" in out  # moved up two lines before redrawing


def test_hide_cursor_emits_show_on_exit():
    buf = io.StringIO()
    with LiveChart(stream=buf, hide_cursor=True) as chart:
        chart.update("x")
    out = buf.getvalue()
    assert CURSOR_HIDE in out
    assert CURSOR_SHOW in out


def test_live_helper_runs_fixed_frames():
    buf = io.StringIO()
    calls = {"n": 0}

    def render():
        calls["n"] += 1
        return f"frame {calls['n']}"

    live(render, frames=3, interval=0, stream=buf)
    assert calls["n"] == 3
    assert "frame 3" in buf.getvalue()
