"""Single and multi-series line charts rendered on a braille canvas."""

from __future__ import annotations

from typing import List, Optional, Sequence

from .._core.canvas import make_canvas
from .._core.color import Painter
from .._core.frame import render_framed
from .._core.scale import nice_bounds, scale, to_floats
from ._common import is_2d, resolve_painter, resolve_unicode, resolve_width

__all__ = ["line"]


def _as_series(data) -> List[List[float]]:
    """Normalise *data* into a list of float series."""
    if is_2d(data):
        return [to_floats(s) for s in data]
    return [to_floats(data)]


def line(
    data,
    x: Optional[Sequence[float]] = None,
    *,
    labels: Optional[Sequence[str]] = None,
    width: Optional[int] = None,
    height: int = 15,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
    title: Optional[str] = None,
    y_min: Optional[float] = None,
    y_max: Optional[float] = None,
) -> str:
    """Render *data* as a line chart.

    Parameters
    ----------
    data:
        A single sequence of y-values, or a sequence of such sequences for a
        multi-series chart.
    x:
        Optional shared x-values. Defaults to ``0, 1, 2, ...``.
    labels:
        Series names shown in the legend (multi-series only).
    width:
        Chart width in columns (auto from terminal when ``None``).
    height:
        Chart height in text rows.
    y_min, y_max:
        Fix the y-axis range instead of deriving it from the data.
    """
    series = [s for s in _as_series(data) if s]
    if not series:
        return ""

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    cells_w = resolve_width(width, default=60, reserve=10)
    cells_h = max(1, int(height))

    canvas = make_canvas(cells_w, cells_h, use_unicode)

    # X axis spans the longest series (or supplied x values).
    if x is not None:
        xs_master = to_floats(x)
        x_lo, x_hi = nice_bounds(min(xs_master), max(xs_master))
    else:
        longest = max(len(s) for s in series)
        x_lo, x_hi = 0.0, float(max(1, longest - 1))

    all_y = [v for s in series for v in s]
    y_lo = y_min if y_min is not None else min(all_y)
    y_hi = y_max if y_max is not None else max(all_y)
    y_lo, y_hi = nice_bounds(y_lo, y_hi)

    px_w, px_h = canvas.px_width - 1, canvas.px_height - 1

    for idx, s in enumerate(series):
        color_rgb = painter.theme.series(idx) if painter.enabled else None
        if x is not None:
            xs = to_floats(x)[: len(s)]
        else:
            xs = list(range(len(s)))
        points = []
        for xv, yv in zip(xs, s):
            px = scale(float(xv), x_lo, x_hi, 0, px_w)
            py = scale(float(yv), y_lo, y_hi, px_h, 0)  # invert: hi at top
            points.append((px, py))
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            canvas.line(x0, y0, x1, y1, color_rgb)
        if len(points) == 1:
            canvas.set(points[0][0], points[0][1], color_rgb)

    legend = None
    if labels and len(series) > 1:
        legend = [(str(name), i) for i, name in enumerate(labels)]

    return render_framed(
        canvas,
        (x_lo, x_hi),
        (y_lo, y_hi),
        painter=painter,
        unicode=use_unicode,
        title=title,
        legend=legend,
    )
