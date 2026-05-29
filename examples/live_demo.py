"""A real-time updating chart. Run: python examples/live_demo.py

Press Ctrl+C to stop. Demonstrates LiveChart updating in place using ANSI
escape codes (no scrolling).
"""

from __future__ import annotations

import math
import random
import time

import termplotx as tp


def main() -> None:
    window: list[float] = []
    t = 0.0
    print("Live sparkline + line (Ctrl+C to stop)\n")
    try:
        with tp.LiveChart() as chart:
            while True:
                t += 0.2
                value = 50 + 30 * math.sin(t) + random.uniform(-5, 5)
                window.append(value)
                window = window[-60:]

                spark = tp.sparkline(window, min=0, max=100, width=60)
                chartlines = tp.line(window, y_min=0, y_max=100, height=10, width=60)
                chart.update(f"latest: {value:6.1f}\n{spark}\n\n{chartlines}")
                time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nstopped.")


if __name__ == "__main__":
    main()
