"""Horizontal and vertical bar charts."""

from __future__ import annotations

from typing import List, Optional, Sequence

from .._core.color import Painter
from .._core.scale import format_number, to_floats
from .._core.symbols import horizontal_ramp, vertical_ramp
from ._common import resolve_painter, resolve_unicode, resolve_width

__all__ = ["bar", "barh", "barv"]


def _coerce(values, labels):
    vals = to_floats(values, drop_invalid=False)
    if labels is None:
        labels = [str(i) for i in range(len(vals))]
    else:
        labels = [str(label) for label in labels]
    if len(labels) != len(vals):
        raise ValueError(
            f"got {len(vals)} values but {len(labels)} labels; they must match"
        )
    return vals, labels


def barh(
    values: Sequence[float],
    labels: Optional[Sequence[str]] = None,
    *,
    width: Optional[int] = None,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
    show_values: bool = True,
) -> str:
    """Render a horizontal bar chart.

    Bars are sized by magnitude relative to the largest absolute value, so a
    mix of positive and negative values is drawn proportionally (the sign is
    shown in the numeric label).

    Parameters
    ----------
    values:
        Bar magnitudes.
    labels:
        One label per bar (defaults to ``0, 1, 2, ...``).
    width:
        Total chart width in columns (auto-detected from the terminal when
        ``None``).
    show_values:
        Append the formatted numeric value after each bar.
    """
    vals, labels = _coerce(values, labels)
    if not vals:
        return ""

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    ramp = horizontal_ramp(use_unicode)
    eighths = len(ramp) - 1

    label_w = max(len(label) for label in labels)
    value_strs = [format_number(v) for v in vals]
    value_w = max(len(s) for s in value_strs) if show_values else 0

    reserve = label_w + value_w + 4
    total = resolve_width(width, default=0, reserve=reserve)
    bar_area = max(1, total)

    maxabs = max((abs(v) for v in vals), default=0.0) or 1.0

    lines: List[str] = []
    for idx, (label, value, vstr) in enumerate(zip(labels, vals, value_strs)):
        frac = abs(value) / maxabs
        filled = frac * bar_area
        full = int(filled)
        rem = filled - full
        partial = ramp[int(round(rem * eighths))] if full < bar_area else ""
        cells = ramp[-1] * full + partial
        cells = cells[:bar_area].ljust(bar_area)
        colored = painter.series(cells, idx)
        line = f"{painter.label(label.rjust(label_w))} {colored}"
        if show_values:
            line += f" {painter.label(vstr.rjust(value_w))}"
        lines.append(line)
    return "\n".join(lines)


def barv(
    values: Sequence[float],
    labels: Optional[Sequence[str]] = None,
    *,
    height: int = 10,
    bar_width: int = 2,
    gap: int = 1,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
    show_values: bool = True,
) -> str:
    """Render a vertical bar (column) chart.

    Parameters
    ----------
    height:
        Chart height in text rows.
    bar_width:
        Width of each column in characters.
    gap:
        Blank columns between bars.
    """
    vals, labels = _coerce(values, labels)
    if not vals:
        return ""

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    ramp = vertical_ramp(use_unicode)
    eighths = len(ramp) - 1
    height = max(1, int(height))
    bar_width = max(1, int(bar_width))
    gap = max(0, int(gap))

    maxabs = max((abs(v) for v in vals), default=0.0) or 1.0

    # Build each column top-to-bottom as a list of `height` glyphs.
    columns: List[List[str]] = []
    for value in vals:
        frac = abs(value) / maxabs
        filled = frac * height  # in cells
        full = int(filled)
        rem = filled - full
        col = [ramp[-1]] * full
        if full < height:
            partial_idx = int(round(rem * eighths))
            if partial_idx > 0:
                col.append(ramp[partial_idx])
        col += [ramp[0]] * (height - len(col))
        columns.append(list(reversed(col)))  # top first

    spacer = " " * gap
    lines: List[str] = []
    for row in range(height):
        cells = []
        for idx, col in enumerate(columns):
            glyph = col[row] * bar_width
            cells.append(painter.series(glyph, idx))
        lines.append(spacer.join(cells))

    # Axis + labels beneath.
    unit = bar_width + gap
    axis_len = unit * len(vals) - gap if vals else 0
    lines.append(painter.axis(("─" if use_unicode else "-") * axis_len))

    label_row = []
    for label in labels:
        label_row.append(label[:bar_width].center(bar_width))
    lines.append((" " * gap).join(painter.label(x) for x in label_row))

    if show_values:
        value_row = []
        for value in vals:
            value_row.append(format_number(value)[:bar_width].center(bar_width))
        lines.append((" " * gap).join(painter.label(x) for x in value_row))

    return "\n".join(lines)


def bar(
    values: Sequence[float],
    labels: Optional[Sequence[str]] = None,
    *,
    orientation: str = "horizontal",
    **kwargs,
) -> str:
    """Render a bar chart, dispatching on *orientation*.

    ``orientation="horizontal"`` (default) calls :func:`barh`;
    ``orientation="vertical"`` calls :func:`barv`.
    """
    orientation = orientation.lower()
    if orientation in ("horizontal", "h"):
        return barh(values, labels, **kwargs)
    if orientation in ("vertical", "v"):
        return barv(values, labels, **kwargs)
    raise ValueError("orientation must be 'horizontal' or 'vertical'")
