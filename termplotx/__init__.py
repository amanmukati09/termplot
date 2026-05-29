"""termplotx — beautiful terminal charts using only the Python standard library.

Quick start
-----------
    import termplotx as tp

    print(tp.sparkline([1, 5, 3, 9, 2, 7]))
    print(tp.line([sin(i / 5) for i in range(60)], title="sine"))
    print(tp.bar([3, 7, 2, 9], labels=["a", "b", "c", "d"]))
    print(tp.histogram(samples, bins=20))

Every renderer returns a plain string, so you can ``print`` it, log it, write it
to a file, or embed it in a TUI. Color and Unicode are auto-detected from the
output stream and degrade gracefully (no color in pipes/CI, ASCII when needed).
"""

from __future__ import annotations

from ._charts.bar import bar, barh, barv
from ._charts.heatmap import heatmap
from ._charts.histogram import histogram
from ._charts.line import line
from ._charts.live import LiveChart, live
from ._charts.scatter import scatter
from ._charts.sparkline import sparkline
from ._core.color import THEMES, Theme, get_theme
from ._core.terminal import supports_color, supports_unicode, terminal_size
from ._io import Table, load

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # charts
    "sparkline",
    "line",
    "bar",
    "barh",
    "barv",
    "histogram",
    "scatter",
    "heatmap",
    # live
    "LiveChart",
    "live",
    # theming
    "THEMES",
    "Theme",
    "get_theme",
    # data
    "load",
    "Table",
    # terminal helpers
    "terminal_size",
    "supports_color",
    "supports_unicode",
]
