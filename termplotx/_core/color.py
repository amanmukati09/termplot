"""ANSI color handling and built-in themes.

Colors are stored as ``(r, g, b)`` tuples and emitted as 24-bit truecolor
escape sequences, which every modern terminal (and Windows 10+ console)
understands. When color is disabled the :class:`Painter` becomes a no-op so the
same chart code produces clean plain-text output for files, pipes and CI logs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Sequence, Tuple

RGB = Tuple[int, int, int]

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

__all__ = [
    "RGB",
    "RESET",
    "Theme",
    "Painter",
    "THEMES",
    "get_theme",
    "fg",
    "bg",
]


def fg(rgb: RGB) -> str:
    """Return the truecolor foreground escape for *rgb*."""
    r, g, b = rgb
    return f"\033[38;2;{r};{g};{b}m"


def bg(rgb: RGB) -> str:
    """Return the truecolor background escape for *rgb*."""
    r, g, b = rgb
    return f"\033[48;2;{r};{g};{b}m"


@dataclass(frozen=True)
class Theme:
    """A named collection of colors used to render a chart.

    ``palette`` is the cycle of colors used for data series; the remaining
    fields style the surrounding chrome (axes, labels, title, grid).
    """

    name: str
    palette: Tuple[RGB, ...]
    axis: RGB
    label: RGB
    title: RGB
    grid: RGB

    def series(self, index: int) -> RGB:
        """Return the palette color for series *index* (wraps around)."""
        return self.palette[index % len(self.palette)]


THEMES: Dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        palette=(
            (97, 175, 239),   # blue
            (152, 195, 121),  # green
            (224, 108, 117),  # red
            (229, 192, 123),  # yellow
            (198, 120, 221),  # magenta
            (86, 182, 194),   # cyan
        ),
        axis=(92, 99, 112),
        label=(171, 178, 191),
        title=(229, 192, 123),
        grid=(60, 64, 72),
    ),
    "light": Theme(
        name="light",
        palette=(
            (0, 92, 197),     # blue
            (34, 134, 58),    # green
            (203, 36, 49),    # red
            (176, 136, 0),    # amber
            (137, 54, 168),   # purple
            (0, 134, 145),    # teal
        ),
        axis=(110, 119, 129),
        label=(36, 41, 46),
        title=(176, 136, 0),
        grid=(208, 215, 222),
    ),
    "neon": Theme(
        name="neon",
        palette=(
            (0, 255, 240),    # cyan
            (255, 0, 200),    # magenta
            (130, 255, 0),    # lime
            (255, 220, 0),    # yellow
            (0, 160, 255),    # electric blue
            (255, 90, 0),     # orange
        ),
        axis=(120, 120, 160),
        label=(220, 220, 255),
        title=(0, 255, 240),
        grid=(70, 70, 110),
    ),
    "minimal": Theme(
        name="minimal",
        palette=(
            (235, 235, 235),
            (180, 180, 180),
            (140, 140, 140),
            (200, 200, 200),
            (160, 160, 160),
            (120, 120, 120),
        ),
        axis=(120, 120, 120),
        label=(190, 190, 190),
        title=(230, 230, 230),
        grid=(80, 80, 80),
    ),
}

#: Theme used when none is specified.
DEFAULT_THEME = "dark"


def get_theme(theme: "str | Theme | None") -> Theme:
    """Resolve *theme* (a name, a :class:`Theme`, or ``None``) to a Theme."""
    if isinstance(theme, Theme):
        return theme
    if theme is None:
        return THEMES[DEFAULT_THEME]
    key = str(theme).lower()
    if key not in THEMES:
        raise ValueError(
            f"unknown theme {theme!r}; choose from {', '.join(sorted(THEMES))}"
        )
    return THEMES[key]


class Painter:
    """Applies (or skips) ANSI colors for a given theme.

    Parameters
    ----------
    theme:
        Theme name, :class:`Theme` instance, or ``None`` for the default.
    enabled:
        Whether to emit color codes. When ``None`` it is auto-detected from
        the output stream via :func:`termplotx._core.terminal.supports_color`.
    """

    def __init__(
        self,
        theme: "str | Theme | None" = None,
        enabled: Optional[bool] = None,
    ) -> None:
        self.theme = get_theme(theme)
        if enabled is None:
            from .terminal import supports_color

            enabled = supports_color()
        self.enabled = bool(enabled)

    def paint(self, text: str, color: Optional[RGB], *, bold: bool = False) -> str:
        """Wrap *text* in foreground *color* (and optional bold)."""
        if not self.enabled or color is None:
            return text
        prefix = fg(color) + (BOLD if bold else "")
        return f"{prefix}{text}{RESET}"

    def paint_bg(self, text: str, color: Optional[RGB]) -> str:
        """Wrap *text* in background *color*."""
        if not self.enabled or color is None:
            return text
        return f"{bg(color)}{text}{RESET}"

    # Convenience accessors for the common chrome colors -------------------
    def axis(self, text: str) -> str:
        return self.paint(text, self.theme.axis)

    def label(self, text: str) -> str:
        return self.paint(text, self.theme.label)

    def title(self, text: str) -> str:
        return self.paint(text, self.theme.title, bold=True)

    def grid(self, text: str) -> str:
        return self.paint(text, self.theme.grid)

    def series(self, text: str, index: int) -> str:
        return self.paint(text, self.theme.series(index))
