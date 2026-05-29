"""Tests for theming and the Painter."""

from __future__ import annotations

import pytest

from termplotx._core.color import THEMES, Painter, Theme, get_theme

from .conftest import has_ansi


def test_four_builtin_themes():
    assert {"dark", "light", "neon", "minimal"} <= set(THEMES)


def test_get_theme_by_name():
    assert get_theme("neon").name == "neon"


def test_get_theme_passthrough_instance():
    t = THEMES["dark"]
    assert get_theme(t) is t


def test_get_theme_default_is_dark():
    assert get_theme(None).name == "dark"


def test_get_theme_unknown_raises():
    with pytest.raises(ValueError):
        get_theme("rainbow")


def test_palette_wraps_around():
    t = THEMES["dark"]
    assert t.series(len(t.palette)) == t.series(0)


def test_painter_disabled_is_plain():
    p = Painter("dark", enabled=False)
    assert p.paint("x", (1, 2, 3)) == "x"
    assert not has_ansi(p.paint("x", (1, 2, 3)))


def test_painter_enabled_wraps_with_reset():
    p = Painter("dark", enabled=True)
    out = p.paint("x", (10, 20, 30))
    assert has_ansi(out)
    assert out.endswith("\x1b[0m")


def test_painter_none_color_is_plain():
    p = Painter("dark", enabled=True)
    assert p.paint("x", None) == "x"


def test_theme_is_frozen():
    with pytest.raises(Exception):
        THEMES["dark"].name = "changed"  # type: ignore[misc]
