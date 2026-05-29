"""Render one of every chart type. Run: python examples/demo_all.py

Tip: on Windows, run with UTF-8 so the block glyphs display correctly:
    set PYTHONUTF8=1 && python examples/demo_all.py
"""

from __future__ import annotations

import math
import random

import termplotx as tp


def section(title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main() -> None:
    random.seed(42)

    section("Sparklines")
    print("cpu   ", tp.sparkline([random.randint(0, 100) for _ in range(40)]))
    print("memory", tp.sparkline([50 + 30 * math.sin(i / 4) for i in range(40)]))

    section("Line chart (multi-series)")
    sin = [math.sin(i / 6) for i in range(70)]
    cos = [math.cos(i / 6) for i in range(70)]
    print(tp.line([sin, cos], labels=["sin", "cos"], title="trig", height=14))

    section("Bar chart (horizontal)")
    print(tp.bar([120, 150, 90, 170, 200, 140],
                 labels=["Jan", "Feb", "Mar", "Apr", "May", "Jun"]))

    section("Bar chart (vertical)")
    print(tp.barv([3, 7, 2, 9, 5, 8, 4],
                  labels=["a", "b", "c", "d", "e", "f", "g"], height=10))

    section("Histogram")
    data = [random.gauss(0, 1) for _ in range(1000)]
    print(tp.histogram(data, bins=15))

    section("Scatter plot")
    xs = [random.gauss(0, 1) for _ in range(200)]
    ys = [x * 2 + random.gauss(0, 0.5) for x in xs]
    print(tp.scatter(xs, ys, title="y ≈ 2x + noise", height=18))

    section("Heatmap")
    grid = [[math.sin(i / 3) * math.cos(j / 3) for j in range(16)] for i in range(8)]
    print(tp.heatmap(grid))

    section("Themes")
    for theme in ("dark", "light", "neon", "minimal"):
        print(f"{theme:8}", tp.sparkline([1, 4, 2, 8, 5, 7, 3, 9], theme=theme, color=True))


if __name__ == "__main__":
    main()
