"""Real-time, in-place chart updates using ANSI cursor movement."""

from __future__ import annotations

import sys
from typing import IO, Callable, Optional

from .._core.terminal import CLEAR_LINE, CURSOR_HIDE, CURSOR_SHOW, move_up

__all__ = ["LiveChart", "live"]


class LiveChart:
    """Redraw a multi-line chart in place without scrolling the terminal.

    Use it as a context manager so the cursor is always restored, even on
    error::

        with LiveChart() as chart:
            for frame in stream():
                chart.update(termplotx.sparkline(frame))

    Parameters
    ----------
    stream:
        Output stream (default: ``sys.stdout``).
    hide_cursor:
        Hide the cursor while the chart is live.
    """

    def __init__(self, stream: Optional[IO] = None, *, hide_cursor: bool = True) -> None:
        self.stream = stream if stream is not None else sys.stdout
        self.hide_cursor = hide_cursor
        self._last_lines = 0
        self._started = False

    def __enter__(self) -> "LiveChart":
        self._started = True
        if self.hide_cursor:
            self._write(CURSOR_HIDE)
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if self.hide_cursor:
            self._write(CURSOR_SHOW)
        self._flush()
        self._started = False

    def _write(self, text: str) -> None:
        try:
            self.stream.write(text)
        except Exception:
            pass

    def _flush(self) -> None:
        try:
            self.stream.flush()
        except Exception:
            pass

    def update(self, text: str) -> None:
        """Replace the previous frame with *text* (a possibly multi-line str)."""
        lines = text.split("\n")
        if self._last_lines:
            self._write(move_up(self._last_lines))
        for line in lines:
            self._write(CLEAR_LINE + line + "\n")
        self._last_lines = len(lines)
        self._flush()


def live(
    render: Callable[[], str],
    *,
    frames: Optional[int] = None,
    interval: float = 0.2,
    stream: Optional[IO] = None,
) -> None:
    """Convenience loop that repeatedly calls *render* and draws the result.

    Parameters
    ----------
    render:
        Callable returning the chart text for the current frame.
    frames:
        Number of frames to draw, or ``None`` to run until ``KeyboardInterrupt``.
    interval:
        Seconds to sleep between frames.
    """
    import time

    count = 0
    with LiveChart(stream=stream) as chart:
        try:
            while frames is None or count < frames:
                chart.update(render())
                count += 1
                if frames is None or count < frames:
                    time.sleep(interval)
        except KeyboardInterrupt:
            pass
