"""Numeric helpers: coercion, axis bounds, tick generation and binning.

The histogram binning uses NumPy when it is installed (faster for large inputs)
and otherwise a pure-Python implementation that produces identical results.
"""

from __future__ import annotations

import math
from typing import Iterable, List, Optional, Sequence, Tuple

__all__ = [
    "to_floats",
    "minmax",
    "nice_bounds",
    "nice_ticks",
    "format_number",
    "histogram_bins",
    "scale",
]


def _is_number(value) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return not (isinstance(value, float) and math.isnan(value))
    return False


def to_floats(data: Iterable, *, drop_invalid: bool = True) -> List[float]:
    """Coerce an iterable of values to ``float``.

    Strings that look like numbers are parsed; ``None``, empty strings and
    NaNs are dropped when *drop_invalid* is true (the default) and otherwise
    raise :class:`ValueError`.
    """
    out: List[float] = []
    for value in data:
        if value is None:
            if drop_invalid:
                continue
            raise ValueError("encountered None in numeric data")
        if isinstance(value, bool):
            out.append(float(value))
            continue
        if isinstance(value, (int, float)):
            if isinstance(value, float) and math.isnan(value):
                if drop_invalid:
                    continue
                raise ValueError("encountered NaN in numeric data")
            out.append(float(value))
            continue
        text = str(value).strip()
        if not text:
            if drop_invalid:
                continue
            raise ValueError("encountered empty value in numeric data")
        try:
            out.append(float(text))
        except ValueError:
            if drop_invalid:
                continue
            raise ValueError(f"could not parse {value!r} as a number") from None
    return out


def minmax(values: Sequence[float]) -> Tuple[float, float]:
    """Return ``(min, max)`` of *values* (raises on empty input)."""
    if not values:
        raise ValueError("cannot compute min/max of empty data")
    return min(values), max(values)


def nice_bounds(lo: float, hi: float) -> Tuple[float, float]:
    """Return slightly padded, sensible bounds for an axis.

    Handles the degenerate ``lo == hi`` case so a flat series still renders.
    """
    if lo > hi:
        lo, hi = hi, lo
    if lo == hi:
        if lo == 0:
            return -1.0, 1.0
        pad = abs(lo) * 0.5
        return lo - pad, hi + pad
    return lo, hi


def nice_ticks(lo: float, hi: float, count: int = 5) -> List[float]:
    """Return up to *count* human-friendly tick values spanning [lo, hi]."""
    count = max(2, count)
    lo, hi = nice_bounds(lo, hi)
    span = hi - lo
    raw_step = span / (count - 1)
    magnitude = 10 ** math.floor(math.log10(raw_step)) if raw_step > 0 else 1
    residual = raw_step / magnitude
    if residual < 1.5:
        step = 1 * magnitude
    elif residual < 3:
        step = 2 * magnitude
    elif residual < 7:
        step = 5 * magnitude
    else:
        step = 10 * magnitude
    start = math.floor(lo / step) * step
    ticks: List[float] = []
    value = start
    # Guard against runaway loops from floating point edge cases.
    for _ in range(count * 4):
        if value > hi + step * 0.5:
            break
        if value >= lo - step * 0.5:
            ticks.append(round(value, 10))
        value += step
    return ticks or [lo, hi]


def format_number(value: float, width: Optional[int] = None) -> str:
    """Format *value* compactly (trims trailing zeros), optionally padded."""
    if value == 0:
        text = "0"
    elif abs(value) >= 1e6 or (abs(value) < 1e-3 and value != 0):
        text = f"{value:.2e}"
    else:
        text = f"{value:.4f}".rstrip("0").rstrip(".")
        if text in ("", "-"):
            text = "0"
    if width is not None:
        text = text.rjust(width)
    return text


def scale(value: float, lo: float, hi: float, out_lo: float, out_hi: float) -> float:
    """Linearly map *value* from [lo, hi] onto [out_lo, out_hi]."""
    if hi == lo:
        return (out_lo + out_hi) / 2
    t = (value - lo) / (hi - lo)
    return out_lo + t * (out_hi - out_lo)


def _auto_bin_count(n: int) -> int:
    """Sturges' rule, clamped to a sensible terminal-friendly range."""
    if n <= 1:
        return 1
    return max(1, min(50, int(math.ceil(math.log2(n) + 1))))


def histogram_bins(
    values: Iterable[float],
    bins: Optional[int] = None,
    *,
    range: Optional[Tuple[float, float]] = None,
) -> Tuple[List[int], List[float]]:
    """Compute histogram counts and bin edges.

    Returns ``(counts, edges)`` where ``len(edges) == len(counts) + 1``.
    Uses NumPy when available, else a pure-Python fallback.
    """
    vals = to_floats(values)
    if not vals:
        return [], []
    nbins = bins if bins and bins > 0 else _auto_bin_count(len(vals))

    if range is not None:
        lo, hi = float(range[0]), float(range[1])
    else:
        lo, hi = min(vals), max(vals)
    if hi <= lo:
        hi = lo + 1.0

    try:
        import numpy as np  # type: ignore

        counts_np, edges_np = np.histogram(np.asarray(vals, dtype=float), bins=nbins, range=(lo, hi))
        return [int(c) for c in counts_np.tolist()], [float(e) for e in edges_np.tolist()]
    except Exception:
        pass

    width = (hi - lo) / nbins
    counts = [0] * nbins
    edges = [lo + i * width for i in range(nbins + 1)]
    edges[-1] = hi
    for v in vals:
        if v < lo or v > hi:
            continue
        idx = int((v - lo) / width)
        if idx >= nbins:
            idx = nbins - 1
        counts[idx] += 1
    return counts, edges
