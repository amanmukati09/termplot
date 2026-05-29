"""Shared pytest fixtures and helpers for the termplotx test suite."""

from __future__ import annotations

import pytest

ESC = "\x1b"  # ANSI escape introducer


def has_ansi(text: str) -> bool:
    """Return True if *text* contains an ANSI escape sequence."""
    return ESC in text


@pytest.fixture
def seq():
    """A small deterministic numeric sequence."""
    return [1, 5, 3, 9, 2, 7, 4, 8]


@pytest.fixture
def csv_file(tmp_path):
    """Write a small CSV with a header and return its path."""
    p = tmp_path / "data.csv"
    p.write_text(
        "month,sales,returns\n"
        "Jan,120,12\n"
        "Feb,150,18\n"
        "Mar,90,9\n"
        "Apr,170,21\n",
        encoding="utf-8",
    )
    return p


@pytest.fixture
def json_file(tmp_path):
    """Write a small dict-of-lists JSON file and return its path."""
    p = tmp_path / "data.json"
    p.write_text('{"x": [0, 1, 2, 3], "y": [0, 1, 4, 9]}', encoding="utf-8")
    return p


@pytest.fixture(autouse=True)
def _neutralise_color_env(monkeypatch):
    """Neutralise NO_COLOR/FORCE_COLOR so tests control color explicitly."""
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("TERMPLOT_ASCII", raising=False)
