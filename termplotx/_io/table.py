"""A minimal tabular container shared by all loaders."""

from __future__ import annotations

from typing import List, Optional, Sequence, Union

from .._core.scale import to_floats

ColumnKey = Union[int, str]


class Table:
    """A simple in-memory table of string/number cells.

    Attributes
    ----------
    headers:
        Column names, or ``None`` when the source had no header row.
    rows:
        List of rows, each a list of cell values.
    """

    def __init__(self, rows: Sequence[Sequence], headers: Optional[Sequence[str]] = None):
        self.rows: List[List] = [list(r) for r in rows]
        self.headers: Optional[List[str]] = list(headers) if headers is not None else None

    @property
    def ncols(self) -> int:
        if self.headers:
            return len(self.headers)
        return max((len(r) for r in self.rows), default=0)

    @property
    def nrows(self) -> int:
        return len(self.rows)

    def _resolve(self, key: ColumnKey) -> int:
        """Map a column name or index to a column index."""
        if isinstance(key, int):
            idx = key
            if idx < 0:
                idx += self.ncols
            if not 0 <= idx < self.ncols:
                raise IndexError(f"column index {key} out of range (ncols={self.ncols})")
            return idx
        if self.headers and key in self.headers:
            return self.headers.index(key)
        raise KeyError(f"no column named {key!r}; available: {self.headers}")

    def column(self, key: ColumnKey) -> List:
        """Return the raw cell values for a column."""
        idx = self._resolve(key)
        return [row[idx] if idx < len(row) else None for row in self.rows]

    def column_floats(self, key: ColumnKey) -> List[float]:
        """Return a column coerced to floats (non-numeric cells dropped)."""
        return to_floats(self.column(key))

    def numeric_columns(self) -> List[int]:
        """Return indices of columns that are mostly numeric."""
        numeric: List[int] = []
        for idx in range(self.ncols):
            values = [row[idx] for row in self.rows if idx < len(row)]
            if not values:
                continue
            parsed = to_floats(values)
            if parsed and len(parsed) >= max(1, len(values) // 2):
                numeric.append(idx)
        return numeric

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Table(nrows={self.nrows}, ncols={self.ncols}, headers={self.headers})"
