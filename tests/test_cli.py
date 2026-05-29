"""Tests for the termplotx command-line interface."""

from __future__ import annotations

import pytest

from termplotx.cli import main


def test_sparkline_inline(capsys):
    rc = main(["sparkline", "1", "2", "3", "4", "--no-color"])
    out = capsys.readouterr().out
    assert rc == 0
    assert out.strip()


def test_bar_from_csv(capsys, csv_file):
    rc = main(["bar", str(csv_file), "--column", "sales", "--label", "month", "--no-color"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Jan" in out


def test_line_multi_column(capsys, csv_file):
    rc = main(["line", str(csv_file), "-c", "sales", "-c", "returns", "--no-color", "--width", "30"])
    assert rc == 0
    assert capsys.readouterr().out.strip()


def test_hist_from_csv(capsys, csv_file):
    rc = main(["hist", str(csv_file), "-c", "sales", "--bins", "3", "--no-color"])
    assert rc == 0


def test_scatter_from_json(capsys, json_file):
    rc = main(["scatter", str(json_file), "--x", "x", "--y", "y", "--no-color"])
    assert rc == 0
    assert capsys.readouterr().out.strip()


def test_heatmap_from_csv(capsys, csv_file):
    rc = main(["heatmap", str(csv_file), "--no-color"])
    assert rc == 0


def test_plot_autodetect(capsys, csv_file):
    rc = main(["plot", str(csv_file), "--no-color"])
    assert rc == 0
    assert capsys.readouterr().out.strip()


def test_missing_file_returns_2(capsys):
    rc = main(["line", "does_not_exist.csv", "--no-color"])
    err = capsys.readouterr().err
    assert rc == 2
    assert "not found" in err


def test_version_exits_zero():
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0


def test_no_subcommand_errors():
    with pytest.raises(SystemExit):
        main([])


def test_force_color_outputs_ansi(capsys):
    rc = main(["sparkline", "1", "2", "3", "--color"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "\x1b" in out


def test_ascii_flag(capsys):
    rc = main(["sparkline", "1", "5", "9", "--ascii", "--no-color"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "▁" not in out
