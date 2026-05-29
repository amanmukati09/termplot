"""Sub-character drawing surfaces for line and scatter plots.

:class:`BrailleCanvas` packs a 2x4 grid of dots into every terminal cell using
Unicode braille (U+2800-U+28FF), giving ~8x the resolution of one character.
:class:`AsciiCanvas` is a 1:1 fallback used when Unicode is unavailable.

Both share the same interface so charts can pick one at runtime:

* ``width`` / ``height``     -> size in *cells*
* ``px_width`` / ``px_height`` -> drawable resolution in *pixels*
* ``set(x, y, color=None)``  -> light a pixel (origin top-left)
* ``line(x0, y0, x1, y1)``   -> draw a straight line (Bresenham)
* ``rows(painter=None)``     -> list of rendered strings, top to bottom
"""

from __future__ import annotations

from typing import List, Optional, Protocol

from .color import RGB, Painter
from .symbols import BRAILLE_BASE, BRAILLE_BITS


class Canvas(Protocol):  # pragma: no cover - structural typing only
    width: int
    height: int
    px_width: int
    px_height: int

    def set(self, x: float, y: float, color: Optional[RGB] = None) -> None: ...

    def line(
        self, x0: float, y0: float, x1: float, y1: float, color: Optional[RGB] = None
    ) -> None: ...

    def rows(self, painter: Optional[Painter] = None) -> List[str]: ...


def _bresenham(x0: int, y0: int, x1: int, y1: int):
    """Yield integer points along the line from (x0,y0) to (x1,y1)."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        yield x0, y0
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


class BrailleCanvas:
    """A braille-backed drawing surface (2x4 dots per cell)."""

    def __init__(self, width: int, height: int) -> None:
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        self.px_width = self.width * 2
        self.px_height = self.height * 4
        self._dots = [[0] * self.width for _ in range(self.height)]
        self._color = [[None] * self.width for _ in range(self.height)]

    def set(self, x: float, y: float, color: Optional[RGB] = None) -> None:
        xi, yi = int(round(x)), int(round(y))
        if not (0 <= xi < self.px_width and 0 <= yi < self.px_height):
            return
        cx, cy = xi // 2, yi // 4
        self._dots[cy][cx] |= BRAILLE_BITS[yi % 4][xi % 2]
        if color is not None:
            self._color[cy][cx] = color

    def line(
        self, x0: float, y0: float, x1: float, y1: float, color: Optional[RGB] = None
    ) -> None:
        for px, py in _bresenham(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))):
            self.set(px, py, color)

    def rows(self, painter: Optional[Painter] = None) -> List[str]:
        out: List[str] = []
        for row, colors in zip(self._dots, self._color):
            chars: List[str] = []
            for mask, color in zip(row, colors):
                ch = chr(BRAILLE_BASE + mask)
                if painter is not None and color is not None and mask:
                    ch = painter.paint(ch, color)
                chars.append(ch)
            out.append("".join(chars))
        return out


class AsciiCanvas:
    """A 1:1 character drawing surface used when Unicode is unavailable."""

    MARK = "*"

    def __init__(self, width: int, height: int) -> None:
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        self.px_width = self.width
        self.px_height = self.height
        self._grid = [[" "] * self.width for _ in range(self.height)]
        self._color = [[None] * self.width for _ in range(self.height)]

    def set(self, x: float, y: float, color: Optional[RGB] = None) -> None:
        xi, yi = int(round(x)), int(round(y))
        if not (0 <= xi < self.px_width and 0 <= yi < self.px_height):
            return
        self._grid[yi][xi] = self.MARK
        if color is not None:
            self._color[yi][xi] = color

    def line(
        self, x0: float, y0: float, x1: float, y1: float, color: Optional[RGB] = None
    ) -> None:
        for px, py in _bresenham(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))):
            self.set(px, py, color)

    def rows(self, painter: Optional[Painter] = None) -> List[str]:
        out: List[str] = []
        for row, colors in zip(self._grid, self._color):
            chars: List[str] = []
            for ch, color in zip(row, colors):
                if painter is not None and color is not None and ch != " ":
                    ch = painter.paint(ch, color)
                chars.append(ch)
            out.append("".join(chars))
        return out


def make_canvas(width: int, height: int, unicode: bool = True) -> Canvas:
    """Return a :class:`BrailleCanvas` (Unicode) or :class:`AsciiCanvas`."""
    return BrailleCanvas(width, height) if unicode else AsciiCanvas(width, height)
