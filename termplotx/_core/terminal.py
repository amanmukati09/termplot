"""Terminal capability detection and ANSI control sequences.

Everything here degrades gracefully: if a capability cannot be detected or a
platform call fails, we assume the safe default (no color / fixed 80x24 size)
rather than raising.
"""

from __future__ import annotations

import os
import shutil
import sys
from typing import IO, Optional, Tuple

__all__ = [
    "terminal_size",
    "terminal_width",
    "terminal_height",
    "is_a_tty",
    "supports_color",
    "supports_unicode",
    "enable_windows_ansi",
    "CURSOR_UP",
    "CURSOR_HIDE",
    "CURSOR_SHOW",
    "CLEAR_LINE",
    "move_up",
]

#: Fallback size used when the real terminal size cannot be determined.
DEFAULT_SIZE: Tuple[int, int] = (80, 24)


def terminal_size(default: Tuple[int, int] = DEFAULT_SIZE) -> Tuple[int, int]:
    """Return ``(columns, lines)`` for the current terminal.

    Honours the ``COLUMNS`` / ``LINES`` environment variables (via
    :func:`shutil.get_terminal_size`) and falls back to *default* when the
    size cannot be determined (e.g. output is piped to a file).
    """
    try:
        size = shutil.get_terminal_size(fallback=default)
        cols, lines = int(size.columns), int(size.lines)
    except Exception:  # pragma: no cover - extremely defensive
        cols, lines = default
    cols = cols if cols > 0 else default[0]
    lines = lines if lines > 0 else default[1]
    return cols, lines


def terminal_width(default: int = DEFAULT_SIZE[0]) -> int:
    """Return the terminal width in columns."""
    return terminal_size((default, DEFAULT_SIZE[1]))[0]


def terminal_height(default: int = DEFAULT_SIZE[1]) -> int:
    """Return the terminal height in lines."""
    return terminal_size((DEFAULT_SIZE[0], default))[1]


def is_a_tty(stream: Optional[IO] = None) -> bool:
    """Return ``True`` if *stream* (default: stdout) is an interactive TTY."""
    stream = stream if stream is not None else sys.stdout
    try:
        return bool(stream.isatty())
    except Exception:
        return False


def supports_color(stream: Optional[IO] = None) -> bool:
    """Best-effort detection of ANSI color support.

    Precedence:

    1. ``NO_COLOR`` env var set  -> never color (https://no-color.org).
    2. ``FORCE_COLOR`` env var set -> always color.
    3. Non-TTY stream -> no color.
    4. ``TERM=dumb`` -> no color.
    5. On Windows, attempt to enable VT processing and report the result.
    """
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("FORCE_COLOR"):
        return True

    stream = stream if stream is not None else sys.stdout
    if not is_a_tty(stream):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    if sys.platform == "win32":
        return enable_windows_ansi()
    return True


def supports_unicode(stream: Optional[IO] = None) -> bool:
    """Return ``True`` if *stream* can encode the Unicode drawing characters."""
    if os.environ.get("TERMPLOT_ASCII"):
        return False
    stream = stream if stream is not None else sys.stdout
    encoding = (getattr(stream, "encoding", None) or "").lower()
    if "utf" in encoding:
        return True
    # Probe a representative block glyph against the stream encoding.
    try:
        "▇".encode(encoding or "ascii")
        return True
    except Exception:
        return False


_windows_ansi_state: Optional[bool] = None


def enable_windows_ansi() -> bool:
    """Enable ANSI escape processing on the Windows console.

    Tries :mod:`colorama` first (if installed) and otherwise falls back to a
    direct ``SetConsoleMode`` call via :mod:`ctypes`. The result is cached so
    repeated calls are cheap. Returns ``True`` on success.
    """
    global _windows_ansi_state
    if _windows_ansi_state is not None:
        return _windows_ansi_state
    if sys.platform != "win32":
        _windows_ansi_state = True
        return True

    # Preferred path: colorama transparently wraps the console.
    try:
        import colorama  # type: ignore

        colorama.just_fix_windows_console()
        _windows_ansi_state = True
        return True
    except Exception:
        pass

    # Fallback: ask the Win32 console to interpret VT sequences directly.
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
        enable_vt = 0x0004
        std_output_handle = -11
        handle = kernel32.GetStdHandle(std_output_handle)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | enable_vt)
            _windows_ansi_state = True
            return True
    except Exception:
        pass

    _windows_ansi_state = False
    return False


# --- ANSI control sequences -------------------------------------------------

CURSOR_HIDE = "\033[?25l"
CURSOR_SHOW = "\033[?25h"
CLEAR_LINE = "\033[2K"
CURSOR_UP = "\033[A"


def move_up(n: int) -> str:
    """Return the escape sequence to move the cursor up *n* lines."""
    return f"\033[{n}A" if n > 0 else ""
