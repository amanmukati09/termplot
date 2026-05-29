"""Inline single-line sparklines built from eighth-block characters."""

from __future__ import annotations

from typing import Iterable, Optional

from .._core.color import Painter
from .._core.scale import to_floats
from .._core.symbols import vertical_ramp
from ._common import resolve_painter, resolve_unicode

__all__ = ["sparkline"]

# Aliases so the ``min`` / ``max`` keyword params don't shadow the builtins.
_min = min
_max = max


def _resample(values, width: int):
    """Down/up-sample *values* to exactly *width* points via nearest index."""
    n = len(values)
    if width >= n or width <= 0:
        return values
    return [values[int(i * n / width)] for i in range(width)]


def sparkline(
    data: Iterable[float],
    *,
    width: Optional[int] = None,
    min: Optional[float] = None,
    max: Optional[float] = None,
    color: Optional[bool] = None,
    theme: "str | None" = None,
    unicode: Optional[bool] = None,
) -> str:
    """Render *data* as a compact one-line sparkline.

    Parameters
    ----------
    data:
        Any iterable of numbers (or numeric strings).
    width:
        Resample to this many characters. Defaults to ``len(data)``.
    min, max:
        Override the value range used for scaling (handy for fixed-scale
        live charts). Defaults to the data's own min/max.
    color:
        Force color on/off. ``None`` auto-detects from the terminal.
    theme:
        Theme name; the first palette color is used for the line.
    unicode:
        Force Unicode/ASCII glyphs. ``None`` auto-detects.

    Returns
    -------
    str
        A single line containing the sparkline (no trailing newline).
    """
    values = to_floats(data)
    if not values:
        return ""

    painter: Painter = resolve_painter(color, theme)
    use_unicode = resolve_unicode(unicode)
    # Drop the leading blank so the minimum still shows the lowest bar (▁)
    # instead of an empty gap — the conventional sparkline look.
    ramp = vertical_ramp(use_unicode)[1:]
    levels = len(ramp) - 1

    if width is not None:
        values = _resample(values, int(width))

    lo = _min(values) if min is None else float(min)
    hi = _max(values) if max is None else float(max)
    span = hi - lo

    chars = []
    for v in values:
        if span <= 0:
            idx = levels // 2
        else:
            t = (v - lo) / span
            idx = int(round(t * levels))
            idx = 0 if idx < 0 else levels if idx > levels else idx
        chars.append(ramp[idx])

    line = "".join(chars)
    return painter.paint(line, painter.theme.series(0))
