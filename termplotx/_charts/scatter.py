"""Scatter plots rendered on a braille canvas."""

from __future__ import annotations

from typing import Optional, Sequence

from .._core.canvas import make_canvas
from .._core.color import Painter
from .._core.frame import render_framed
from .._core.scale import nice_bounds, scale, to_floats
from ._common import resolve_painter, resolve_unicode, resolve_width

__all__ = ["scatter"]


def scatter(
    x: Sequence[float],
    y: Sequence[float],
    *,
    width: Optional[int] = None,
    height: int = 15,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
    title: Optional[str] = None,
    series: int = 0,
) -> str:
    """Render a scatter plot of paired ``x`` / ``y`` values.

    Parameters
    ----------
    x, y:
        Equal-length sequences of coordinates.
    series:
        Palette index used to color the points.
    """
    xs = to_floats(x)
    ys = to_floats(y)
    if not xs or not ys:
        return ""
    if len(xs) != len(ys):
        raise ValueError(f"x and y must be the same length ({len(xs)} != {len(ys)})")

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    cells_w = resolve_width(width, default=60, reserve=10)
    cells_h = max(1, int(height))
    canvas = make_canvas(cells_w, cells_h, use_unicode)

    x_lo, x_hi = nice_bounds(min(xs), max(xs))
    y_lo, y_hi = nice_bounds(min(ys), max(ys))
    px_w, px_h = canvas.px_width - 1, canvas.px_height - 1
    color_rgb = painter.theme.series(series) if painter.enabled else None

    for xv, yv in zip(xs, ys):
        px = scale(xv, x_lo, x_hi, 0, px_w)
        py = scale(yv, y_lo, y_hi, px_h, 0)
        canvas.set(px, py, color_rgb)

    return render_framed(
        canvas,
        (x_lo, x_hi),
        (y_lo, y_hi),
        painter=painter,
        unicode=use_unicode,
        title=title,
    )
