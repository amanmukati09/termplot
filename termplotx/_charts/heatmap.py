"""2D heatmaps using background color (or shade glyphs as a fallback)."""

from __future__ import annotations

from typing import List, Optional, Sequence

from .._core.color import RGB, Painter
from .._core.scale import format_number, to_floats
from .._core.symbols import shade_ramp
from ._common import resolve_painter, resolve_unicode

__all__ = ["heatmap"]

# A perceptually-ish "magma" gradient (low -> high) used for the color path.
_GRADIENT: Sequence[RGB] = (
    (10, 6, 30),
    (60, 20, 90),
    (150, 40, 100),
    (220, 90, 70),
    (250, 200, 110),
)


def _gradient_color(t: float) -> RGB:
    """Sample the gradient at position ``t`` in [0, 1]."""
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    stops = _GRADIENT
    pos = t * (len(stops) - 1)
    i = int(pos)
    if i >= len(stops) - 1:
        return stops[-1]
    frac = pos - i
    a, b = stops[i], stops[i + 1]
    return (
        int(a[0] + (b[0] - a[0]) * frac),
        int(a[1] + (b[1] - a[1]) * frac),
        int(a[2] + (b[2] - a[2]) * frac),
    )


def heatmap(
    matrix: Sequence[Sequence[float]],
    *,
    row_labels: Optional[Sequence[str]] = None,
    col_labels: Optional[Sequence[str]] = None,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
    cell_width: int = 2,
    show_scale: bool = True,
) -> str:
    """Render a 2D *matrix* as a heatmap.

    When color is available each cell is painted with a gradient background;
    otherwise shade glyphs (``" ░▒▓█"``) encode magnitude. Rows are rendered
    top-to-bottom in input order.

    Parameters
    ----------
    matrix:
        A rectangular sequence of numeric rows.
    row_labels, col_labels:
        Optional axis labels.
    cell_width:
        Characters per cell (>=1). Wider cells read better.
    show_scale:
        Append a ``min .. max`` color-scale legend.
    """
    rows = [to_floats(r, drop_invalid=False) for r in matrix]
    rows = [r for r in rows if r]
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    rows = [r + [0.0] * (ncols - len(r)) for r in rows]

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    cell_width = max(1, int(cell_width))

    flat = [v for r in rows for v in r]
    lo, hi = min(flat), max(flat)
    span = (hi - lo) or 1.0

    ramp = shade_ramp(use_unicode)
    row_label_w = max((len(str(s)) for s in (row_labels or [])), default=0)

    lines: List[str] = []

    if col_labels is not None:
        header_cells = []
        for j in range(ncols):
            text = str(col_labels[j]) if j < len(col_labels) else ""
            header_cells.append(text[:cell_width].center(cell_width))
        lines.append(" " * (row_label_w + 1) + painter.label("".join(header_cells)))

    for i, row in enumerate(rows):
        cells = []
        for value in row:
            t = (value - lo) / span
            if painter.enabled:
                cells.append(painter.paint_bg(" " * cell_width, _gradient_color(t)))
            else:
                idx = int(round(t * (len(ramp) - 1)))
                cells.append(ramp[idx] * cell_width)
        prefix = ""
        if row_labels is not None:
            label = str(row_labels[i]) if i < len(row_labels) else ""
            prefix = painter.label(label.rjust(row_label_w)) + " "
        elif row_label_w:
            prefix = " " * (row_label_w + 1)
        lines.append(prefix + "".join(cells))

    if show_scale:
        if painter.enabled:
            bar = "".join(painter.paint_bg(" ", _gradient_color(k / 11)) for k in range(12))
        else:
            bar = "".join(ramp[int(round(k / 11 * (len(ramp) - 1)))] for k in range(12))
        legend = f"{painter.label(format_number(lo))} {bar} {painter.label(format_number(hi))}"
        lines.append("")
        lines.append(legend)

    return "\n".join(lines)
