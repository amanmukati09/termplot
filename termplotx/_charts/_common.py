"""Shared helpers for resolving render options across charts."""

from __future__ import annotations

from typing import Optional, Tuple

from .._core.color import Painter
from .._core.terminal import supports_unicode, terminal_width


def resolve_painter(color: Optional[bool], theme) -> Painter:
    """Build a :class:`Painter`, auto-detecting color when *color* is None."""
    return Painter(theme, enabled=color)


def resolve_unicode(unicode: Optional[bool]) -> bool:
    """Return the effective Unicode flag (auto-detect when None)."""
    return supports_unicode() if unicode is None else bool(unicode)


def resolve_width(width: Optional[int], default: int = 60, *, reserve: int = 0) -> int:
    """Return an effective chart width in columns.

    When *width* is None the terminal width is used (minus *reserve* columns for
    labels/gutters), clamped to a usable minimum.
    """
    if width is not None:
        return max(1, int(width))
    avail = terminal_width() - reserve
    return max(10, min(default if default else avail, avail))


def is_2d(data) -> bool:
    """Return True if *data* looks like a sequence of sequences."""
    try:
        first = next(iter(data))
    except (TypeError, StopIteration):
        return False
    return isinstance(first, (list, tuple)) or (
        hasattr(first, "__iter__") and not isinstance(first, (str, bytes))
    )
