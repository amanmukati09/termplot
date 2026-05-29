"""Histograms (binned frequency charts)."""

from __future__ import annotations

from typing import Iterable, List, Optional

from .._core.color import Painter
from .._core.scale import format_number, histogram_bins
from .._core.symbols import horizontal_ramp
from ._common import resolve_painter, resolve_unicode, resolve_width

__all__ = ["histogram"]


def histogram(
    data: Iterable[float],
    bins: Optional[int] = None,
    *,
    width: Optional[int] = None,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
    show_counts: bool = True,
) -> str:
    """Render a histogram of *data*.

    Parameters
    ----------
    bins:
        Number of bins. Defaults to an automatic count (Sturges' rule).
        Binning uses NumPy when installed, else a pure-Python fallback.
    width:
        Total chart width in columns (auto from terminal when ``None``).
    show_counts:
        Append the integer count after each bar.
    """
    counts, edges = histogram_bins(data, bins)
    if not counts:
        return ""

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    ramp = horizontal_ramp(use_unicode)
    eighths = len(ramp) - 1

    # Range labels like "[1.0, 2.0)".
    range_labels = [
        f"[{format_number(edges[i])}, {format_number(edges[i + 1])})"
        for i in range(len(counts))
    ]
    label_w = max(len(s) for s in range_labels)
    count_strs = [str(c) for c in counts]
    count_w = max(len(s) for s in count_strs) if show_counts else 0

    reserve = label_w + count_w + 4
    bar_area = max(1, resolve_width(width, default=0, reserve=reserve))
    max_count = max(counts) or 1

    lines: List[str] = []
    for idx, (label, count, cstr) in enumerate(zip(range_labels, counts, count_strs)):
        filled = (count / max_count) * bar_area
        full = int(filled)
        rem = filled - full
        partial = ramp[int(round(rem * eighths))] if full < bar_area else ""
        cells = (ramp[-1] * full + partial)[:bar_area].ljust(bar_area)
        line = f"{painter.label(label.rjust(label_w))} {painter.series(cells, 0)}"
        if show_counts:
            line += f" {painter.label(cstr.rjust(count_w))}"
        lines.append(line)
    return "\n".join(lines)
