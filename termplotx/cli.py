"""Command-line interface for termplotx.

Examples
--------
    termplotx sparkline 1 5 3 9 2 7
    termplotx line data.csv --column price --title "Price"
    termplotx bar data.csv --label name --column score
    termplotx hist data.csv -c value --bins 20
    termplotx scatter data.csv --x lon --y lat
    termplotx heatmap matrix.csv
    cat data.csv | termplotx plot -
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import List, Optional, Sequence

from . import __version__
from ._charts.bar import bar
from ._charts.histogram import histogram
from ._charts.heatmap import heatmap
from ._charts.line import line
from ._charts.scatter import scatter
from ._charts.sparkline import sparkline
from ._core.color import THEMES
from ._io import Table, load


def _eprint(msg: str) -> None:
    print(f"termplotx: {msg}", file=sys.stderr)


def _looks_like_path(token: str) -> bool:
    return token == "-" or os.path.exists(token)


def _gather(args) -> Table:
    """Build a :class:`Table` from --file, inline numbers, a path, or stdin."""
    fmt = getattr(args, "format", None)
    if getattr(args, "file", None):
        return load(args.file, fmt=fmt)
    data: List[str] = getattr(args, "data", []) or []
    if len(data) == 1:
        token = data[0]
        if _looks_like_path(token):
            return load(token, fmt=fmt)
        # A single non-numeric token is treated as a filename so a typo'd or
        # missing path reports "file not found" rather than "no numeric data".
        try:
            float(token)
        except ValueError:
            return load(token, fmt=fmt)
    if data:
        return Table([[v] for v in data], None)
    if not sys.stdin.isatty():
        return load("-", fmt=fmt)
    raise SystemExit("no input data (pass numbers, a file, or pipe via '-')")


def _parse_col(token: str):
    return int(token) if token.lstrip("-").isdigit() else token


def _pick_indices(table: Table, requested: Optional[Sequence[str]]) -> List[int]:
    if requested:
        return [table._resolve(_parse_col(c)) for c in requested]
    cols = table.numeric_columns()
    if not cols:
        raise SystemExit("no numeric columns found in input")
    return cols


def _common_kwargs(args) -> dict:
    color = None
    if getattr(args, "no_color", False):
        color = False
    elif getattr(args, "color", False):
        color = True
    unicode = False if getattr(args, "ascii", False) else None
    return {"color": color, "theme": args.theme, "unicode": unicode}


# --- subcommand handlers ----------------------------------------------------

def _cmd_sparkline(args, table=None) -> str:
    table = table if table is not None else _gather(args)
    idx = _pick_indices(table, args.column)[0]
    return sparkline(table.column_floats(idx), width=args.width, **_common_kwargs(args))


def _cmd_bar(args, table=None) -> str:
    table = table if table is not None else _gather(args)
    idx = _pick_indices(table, args.column)[0]
    values = table.column_floats(idx)
    labels = None
    if args.label is not None:
        labels = [str(v) for v in table.column(table._resolve(_parse_col(args.label)))]
    kwargs = _common_kwargs(args)
    if args.orientation in ("vertical", "v"):
        return bar(values, labels, orientation="vertical", height=args.height or 10, **kwargs)
    return bar(values, labels, orientation="horizontal", width=args.width, **kwargs)


def _cmd_line(args, table=None) -> str:
    table = table if table is not None else _gather(args)
    idxs = _pick_indices(table, args.column)
    x = None
    if args.x is not None:
        x = table.column_floats(table._resolve(_parse_col(args.x)))
        idxs = [i for i in idxs if i != table._resolve(_parse_col(args.x))]
    series = [table.column_floats(i) for i in idxs]
    names = [table.headers[i] if table.headers else str(i) for i in idxs]
    data = series[0] if len(series) == 1 else series
    return line(
        data,
        x=x,
        labels=names,
        width=args.width,
        height=args.height or 15,
        title=args.title,
        **_common_kwargs(args),
    )


def _cmd_hist(args, table=None) -> str:
    table = table if table is not None else _gather(args)
    idx = _pick_indices(table, args.column)[0]
    return histogram(table.column_floats(idx), bins=args.bins, width=args.width, **_common_kwargs(args))


def _cmd_scatter(args, table=None) -> str:
    table = table if table is not None else _gather(args)
    if args.x is not None and args.y is not None:
        xi, yi = table._resolve(_parse_col(args.x)), table._resolve(_parse_col(args.y))
    else:
        nums = table.numeric_columns()
        if len(nums) < 2:
            raise SystemExit("scatter needs two numeric columns (use --x and --y)")
        xi, yi = nums[0], nums[1]
    return scatter(
        table.column_floats(xi),
        table.column_floats(yi),
        width=args.width,
        height=args.height or 15,
        title=args.title,
        **_common_kwargs(args),
    )


def _cmd_heatmap(args, table=None) -> str:
    table = table if table is not None else _gather(args)
    nums = _pick_indices(table, args.column)
    matrix = [[row[i] if i < len(row) else 0 for i in nums] for row in table.rows]
    row_labels = None
    if args.label is not None:
        row_labels = [str(v) for v in table.column(table._resolve(_parse_col(args.label)))]
    col_labels = [table.headers[i] for i in nums] if table.headers else None
    return heatmap(matrix, row_labels=row_labels, col_labels=col_labels, **_common_kwargs(args))


def _cmd_plot(args, table=None) -> str:
    """Auto-pick a sensible chart from the shape of the data."""
    table = table if table is not None else _gather(args)
    nums = table.numeric_columns()
    if not nums:
        raise SystemExit("no numeric data to plot")
    if len(nums) == 2 and table.nrows >= 2:
        # exactly two numeric columns -> scatter
        args.x, args.y = str(nums[0]), str(nums[1])
        return _cmd_scatter(args, table)
    return _cmd_line(args, table)


_COMMANDS = {
    "sparkline": _cmd_sparkline,
    "bar": _cmd_bar,
    "line": _cmd_line,
    "hist": _cmd_hist,
    "scatter": _cmd_scatter,
    "heatmap": _cmd_heatmap,
    "plot": _cmd_plot,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="termplotx",
        description="Beautiful terminal charts from the command line.",
    )
    parser.add_argument("--version", action="version", version=f"termplotx {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p, *, with_height=True):
        p.add_argument("data", nargs="*", help="numbers, a file path, or '-' for stdin")
        p.add_argument("-f", "--file", help="input file (overrides positional data)")
        p.add_argument("--format", help="force input format: csv, tsv, json, txt")
        p.add_argument("-c", "--column", action="append", help="column name/index (repeatable)")
        p.add_argument("--theme", default="dark", choices=sorted(THEMES), help="color theme")
        p.add_argument("--color", action="store_true", help="force color on")
        p.add_argument("--no-color", action="store_true", help="force color off")
        p.add_argument("--ascii", action="store_true", help="ASCII-only glyphs")
        p.add_argument("--width", type=int, help="chart width in columns")
        if with_height:
            p.add_argument("--height", type=int, help="chart height in rows")
        p.add_argument("--title", help="chart title")

    p_spark = sub.add_parser("sparkline", help="inline one-line sparkline")
    add_common(p_spark, with_height=False)

    p_bar = sub.add_parser("bar", help="bar chart")
    add_common(p_bar)
    p_bar.add_argument("--orientation", default="horizontal", choices=["horizontal", "vertical", "h", "v"])
    p_bar.add_argument("--label", help="column to use for bar labels")

    p_line = sub.add_parser("line", help="line chart")
    add_common(p_line)
    p_line.add_argument("--x", help="column to use for x-axis")

    p_hist = sub.add_parser("hist", help="histogram")
    add_common(p_hist, with_height=False)
    p_hist.add_argument("--bins", type=int, help="number of bins")

    p_scatter = sub.add_parser("scatter", help="scatter plot")
    add_common(p_scatter)
    p_scatter.add_argument("--x", help="column for x-axis")
    p_scatter.add_argument("--y", help="column for y-axis")

    p_heat = sub.add_parser("heatmap", help="2D heatmap")
    add_common(p_heat, with_height=False)
    p_heat.add_argument("--label", help="column to use for row labels")

    p_plot = sub.add_parser("plot", help="auto-detect chart type from data")
    add_common(p_plot)
    p_plot.add_argument("--x", help="column for x-axis")
    p_plot.add_argument("--y", help="column for y-axis")
    p_plot.add_argument("--label", help="label column")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    # Ensure optional attrs exist regardless of subcommand.
    for attr in ("x", "y", "label", "bins", "height", "title"):
        if not hasattr(args, attr):
            setattr(args, attr, None)
    handler = _COMMANDS[args.command]
    try:
        output = handler(args)
    except (SystemExit) as exc:
        if isinstance(exc.code, str):
            _eprint(exc.code)
            return 2
        raise
    except FileNotFoundError as exc:
        _eprint(f"file not found: {exc.filename}")
        return 2
    except (ValueError, KeyError, IndexError) as exc:
        _eprint(str(exc))
        return 2
    if output:
        print(output)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
