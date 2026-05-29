"""Load tabular data from many file types (or stdin) into a :class:`Table`.

Supported sources, dispatched by extension:

* ``.csv``                -> comma-separated
* ``.tsv`` / ``.tab``     -> tab-separated
* ``.json``               -> list/array, list-of-lists, list-of-dicts, or
                             dict-of-lists
* ``.txt`` / anything else -> whitespace/newline separated numbers
* ``"-"``                 -> read from stdin (format guessed from content)
"""

from __future__ import annotations

import json
import os
import sys
from typing import Optional

from .csv_reader import parse_csv
from .table import Table

__all__ = ["load", "load_text"]


def _json_to_table(obj) -> Table:
    if isinstance(obj, dict):
        # dict-of-lists -> columns
        headers = list(obj.keys())
        cols = [list(obj[k]) if isinstance(obj[k], (list, tuple)) else [obj[k]] for k in headers]
        n = max((len(c) for c in cols), default=0)
        rows = [[col[i] if i < len(col) else None for col in cols] for i in range(n)]
        return Table(rows, headers)
    if isinstance(obj, list):
        if not obj:
            return Table([], None)
        first = obj[0]
        if isinstance(first, dict):
            headers = list(first.keys())
            rows = [[row.get(h) for h in headers] for row in obj]
            return Table(rows, headers)
        if isinstance(first, (list, tuple)):
            return Table([list(r) for r in obj], None)
        # flat list of scalars -> single column
        return Table([[v] for v in obj], None)
    # scalar
    return Table([[obj]], None)


def _tokens_table(text: str) -> Table:
    """Whitespace semantics: a consistent grid stays 2D, else a flat column.

    ``"1 2 3"``        -> one column of three values
    ``"1 2\\n3 4"``    -> a 2x2 table (every row has the same width > 1)
    """
    rows = [line.split() for line in text.splitlines() if line.strip()]
    widths = {len(r) for r in rows}
    if len(rows) > 1 and widths == {next(iter(widths))} and widths != {1}:
        return Table(rows, None)
    tokens = [tok for row in rows for tok in row]
    return Table([[t] for t in tokens], None)


def load_text(text: str, *, fmt: Optional[str] = None) -> Table:
    """Parse raw *text* into a :class:`Table`, guessing the format if needed."""
    fmt = (fmt or "").lower().lstrip(".")
    stripped = text.lstrip()
    if not stripped:
        return Table([], None)

    if fmt == "json" or (not fmt and stripped[:1] in ("[", "{")):
        return _json_to_table(json.loads(text))
    if fmt in ("tsv", "tab"):
        return parse_csv(text, delimiter="\t")
    if fmt == "csv":
        return parse_csv(text, delimiter=",")
    if fmt in ("txt", "text", "dat"):
        return _tokens_table(text)

    # Unknown format: if the text has a real delimiter and parses to >1 column,
    # treat it as delimited; otherwise fall back to whitespace tokens.
    if any(d in text for d in (",", "\t", ";")):
        table = parse_csv(text)
        if table.ncols > 1:
            return table
    return _tokens_table(text)


def load(path: str, *, fmt: Optional[str] = None, encoding: str = "utf-8") -> Table:
    """Load data from *path* (or ``"-"`` for stdin) into a :class:`Table`.

    Parameters
    ----------
    path:
        File path, or ``"-"`` to read from standard input.
    fmt:
        Force a format (``csv``, ``tsv``, ``json``, ``txt``); inferred from the
        file extension when omitted.
    """
    if path == "-":
        return load_text(sys.stdin.read(), fmt=fmt)
    if fmt is None:
        fmt = os.path.splitext(path)[1].lstrip(".").lower() or None
    with open(path, "r", encoding=encoding, newline="") as fh:
        return load_text(fh.read(), fmt=fmt)
