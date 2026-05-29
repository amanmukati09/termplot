"""Data loading utilities for termplotx (CSV/TSV/JSON/TXT/stdin)."""

from .loader import load, load_text
from .table import Table

__all__ = ["load", "load_text", "Table"]
