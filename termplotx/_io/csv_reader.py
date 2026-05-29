"""CSV / TSV / delimited-text parsing into :class:`Table`."""

from __future__ import annotations

import csv
import io
from typing import List, Optional

from .table import Table


def _looks_numeric(cell: str) -> bool:
    cell = cell.strip()
    if not cell:
        return False
    try:
        float(cell)
        return True
    except ValueError:
        return False


def _detect_header(rows: List[List[str]]) -> bool:
    """Heuristic: a header exists if row 0 is non-numeric but later rows are."""
    if len(rows) < 2:
        return False
    first = rows[0]
    rest = rows[1:]
    first_numeric = sum(_looks_numeric(c) for c in first)
    rest_numeric = sum(_looks_numeric(c) for row in rest for c in row)
    rest_cells = sum(len(row) for row in rest) or 1
    # Header likely if the first row has no numbers but the body is numeric.
    return first_numeric == 0 and (rest_numeric / rest_cells) > 0.5


def parse_csv(text: str, *, delimiter: Optional[str] = None, has_header: Optional[bool] = None) -> Table:
    """Parse delimited *text* into a :class:`Table`.

    The delimiter is sniffed from the sample when not given (comma fallback),
    and the presence of a header row is auto-detected unless *has_header* is
    set explicitly.
    """
    sample = text[:4096]
    if delimiter is None:
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",\t;| ")
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = "\t" if "\t" in sample else ","

    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return Table([], None)

    if has_header is None:
        has_header = _detect_header(rows)

    if has_header:
        headers = [h.strip() for h in rows[0]]
        return Table(rows[1:], headers)
    return Table(rows, None)
