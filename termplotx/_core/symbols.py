"""Unicode drawing characters (with ASCII fallbacks).

Two character sets are provided for every glyph group: a crisp Unicode set and
a plain-ASCII set used when the terminal cannot render Unicode (detected via
:func:`termplotx._core.terminal.supports_unicode`).
"""

from __future__ import annotations

from typing import List, Tuple

__all__ = [
    "BAR_VERTICAL",
    "BAR_HORIZONTAL",
    "SHADES",
    "BAR_VERTICAL_ASCII",
    "BAR_HORIZONTAL_ASCII",
    "SHADES_ASCII",
    "BRAILLE_BASE",
    "BRAILLE_BITS",
    "BOX",
    "BOX_ASCII",
    "vertical_ramp",
    "horizontal_ramp",
    "shade_ramp",
]

# Eighth-block ramps. Index 0 is empty, index 8 is full.
BAR_VERTICAL: str = " ▁▂▃▄▅▆▇█"
BAR_HORIZONTAL: str = " ▏▎▍▌▋▊▉█"
SHADES: str = " ░▒▓█"

BAR_VERTICAL_ASCII: str = " .:-=+*#@"
BAR_HORIZONTAL_ASCII: str = " .:-=+*#@"
SHADES_ASCII: str = " .:#@"

# Braille: a 2x4 dot matrix per character starting at U+2800.
BRAILLE_BASE: int = 0x2800

#: ``BRAILLE_BITS[dy][dx]`` -> bit to OR into the cell (dx in 0..1, dy in 0..3).
BRAILLE_BITS: Tuple[Tuple[int, int], ...] = (
    (0x01, 0x08),
    (0x02, 0x10),
    (0x04, 0x20),
    (0x40, 0x80),
)

#: Box-drawing characters used to frame plots.
BOX = {
    "h": "─",
    "v": "│",
    "tl": "┌",
    "tr": "┐",
    "bl": "└",
    "br": "┘",
    "cross": "┼",
    "tee_l": "┤",
    "tee_r": "├",
    "tee_d": "┬",
    "tee_u": "┴",
}

BOX_ASCII = {
    "h": "-",
    "v": "|",
    "tl": "+",
    "tr": "+",
    "bl": "+",
    "br": "+",
    "cross": "+",
    "tee_l": "+",
    "tee_r": "+",
    "tee_d": "+",
    "tee_u": "+",
}


def vertical_ramp(unicode: bool = True) -> str:
    """Return the vertical eighth-block ramp (or ASCII fallback)."""
    return BAR_VERTICAL if unicode else BAR_VERTICAL_ASCII


def horizontal_ramp(unicode: bool = True) -> str:
    """Return the horizontal eighth-block ramp (or ASCII fallback)."""
    return BAR_HORIZONTAL if unicode else BAR_HORIZONTAL_ASCII


def shade_ramp(unicode: bool = True) -> str:
    """Return the shade ramp ``" ░▒▓█"`` (or ASCII fallback)."""
    return SHADES if unicode else SHADES_ASCII


def box(unicode: bool = True):
    """Return the box-drawing character map (or ASCII fallback)."""
    return BOX if unicode else BOX_ASCII
