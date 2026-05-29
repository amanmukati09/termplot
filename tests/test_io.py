"""Tests for the data loaders (CSV/TSV/JSON/TXT) and Table."""

from __future__ import annotations

from termplotx._io import Table, load, load_text


def test_csv_header_detection():
    t = load_text("a,b\n1,2\n3,4\n", fmt="csv")
    assert t.headers == ["a", "b"]
    assert t.column_floats("a") == [1.0, 3.0]


def test_csv_without_header():
    t = load_text("1,2\n3,4\n", fmt="csv")
    assert t.headers is None
    assert t.column_floats(0) == [1.0, 3.0]


def test_tsv_parsing():
    t = load_text("x\ty\n1\t2\n", fmt="tsv")
    assert t.column_floats("y") == [2.0]


def test_json_dict_of_lists():
    t = load_text('{"x": [1, 2], "y": [3, 4]}', fmt="json")
    assert t.headers == ["x", "y"]
    assert t.column_floats("y") == [3.0, 4.0]


def test_json_list_of_lists():
    t = load_text("[[1, 2], [3, 4]]", fmt="json")
    assert t.column_floats(0) == [1.0, 3.0]


def test_json_list_of_dicts():
    t = load_text('[{"a": 1}, {"a": 2}]', fmt="json")
    assert t.column_floats("a") == [1.0, 2.0]


def test_json_flat_list():
    t = load_text("[1, 2, 3]", fmt="json")
    assert t.column_floats(0) == [1.0, 2.0, 3.0]


def test_plain_numbers_txt():
    t = load_text("1 2 3 4 5", fmt="txt")
    assert t.column_floats(0) == [1.0, 2.0, 3.0, 4.0, 5.0]


def test_empty_text():
    t = load_text("", fmt=None)
    assert t.ncols == 0


def test_numeric_columns_detection():
    t = Table([["a", 1], ["b", 2]], ["name", "val"])
    assert t.numeric_columns() == [1]


def test_column_by_name_and_index_agree():
    t = Table([[1, 2], [3, 4]], ["x", "y"])
    assert t.column_floats("y") == t.column_floats(1)


def test_unknown_column_raises():
    t = Table([[1]], ["x"])
    try:
        t.column("nope")
    except KeyError:
        return
    raise AssertionError("expected KeyError")


def test_load_from_file(csv_file):
    t = load(str(csv_file))
    assert "sales" in (t.headers or [])
    assert t.column_floats("sales") == [120.0, 150.0, 90.0, 170.0]
