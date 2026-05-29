"""Render a drawing canvas inside a labelled axis frame.

Shared by the line and scatter charts. Produces a list of strings that look
like::

      title
     12 ┤   ⢀⠔
        │ ⡠⠊
      0 ┤⠊
        └────────────
        0          100
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from .canvas import Canvas
from .color import Painter
from .scale import format_number
from .symbols import box


def _y_labels(y_lo: float, y_hi: float, rows: int) -> List[str]:
    """Build one right-justified y label per canvas row (top -> bottom)."""
    labels = [""] * rows
    top = format_number(y_hi)
    bottom = format_number(y_lo)
    labels[0] = top
    labels[-1] = bottom
    if rows >= 3:
        labels[rows // 2] = format_number((y_lo + y_hi) / 2)
    width = max((len(s) for s in labels), default=1)
    return [s.rjust(width) for s in labels]


def render_framed(
    canvas: Canvas,
    x_range: Tuple[float, float],
    y_range: Tuple[float, float],
    *,
    painter: Painter,
    unicode: bool = True,
    title: Optional[str] = None,
    legend: Optional[Sequence[Tuple[str, int]]] = None,
) -> str:
    """Return the canvas wrapped in a y/x axis frame as a single string.

    Parameters
    ----------
    canvas:
        A populated drawing surface.
    x_range, y_range:
        ``(min, max)`` data bounds for each axis (used only for labels).
    legend:
        Optional sequence of ``(label, series_index)`` pairs rendered below
        the chart, colored to match each series.
    """
    bx = box(unicode)
    body = canvas.rows(painter)
    rows = len(body)
    y_labels = _y_labels(y_range[0], y_range[1], rows)
    gutter = len(y_labels[0]) if y_labels else 1

    lines: List[str] = []
    if title:
        lines.append(" " * (gutter + 1) + painter.title(title))

    for label, content in zip(y_labels, body):
        tick = bx["tee_l"] if label.strip() else bx["v"]
        lines.append(f"{painter.label(label)} {painter.axis(tick)}{content}")

    # Bottom axis: corner + horizontal rule spanning the body width.
    axis_width = canvas.width
    bottom = " " * gutter + " " + painter.axis(bx["bl"] + bx["h"] * axis_width)
    lines.append(bottom)

    # X axis labels: min (left), mid (center), max (right).
    x_lo = format_number(x_range[0])
    x_mid = format_number((x_range[0] + x_range[1]) / 2)
    x_hi = format_number(x_range[1])
    axis_line = list(" " * max(axis_width, len(x_lo) + len(x_hi) + 1))
    axis_line[: len(x_lo)] = x_lo
    if len(axis_line) >= len(x_hi):
        axis_line[len(axis_line) - len(x_hi):] = x_hi
    mid_start = max(0, (len(axis_line) - len(x_mid)) // 2)
    if mid_start + len(x_mid) <= len(axis_line):
        # only place the mid label if it does not collide with the edges
        if mid_start > len(x_lo) and mid_start + len(x_mid) < len(axis_line) - len(x_hi):
            axis_line[mid_start: mid_start + len(x_mid)] = x_mid
    lines.append(" " * (gutter + 2) + painter.label("".join(axis_line)))

    if legend:
        marker = "■" if unicode else "#"
        parts = [painter.series(f"{marker} {name}", idx) for name, idx in legend]
        lines.append(" " * (gutter + 2) + "  ".join(parts))

    return "\n".join(lines)
