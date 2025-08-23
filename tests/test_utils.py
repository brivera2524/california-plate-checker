import os
import csv
import sys
import tempfile
import pytest

from plate_checker.utils import load_plates_from_text, save_to_file


def test_load_filters_and_sorts(tmp_path):
    # Given a mixed input file
    p = tmp_path / "plates.txt"
    # "a" too short; "12345678" too long; "bad-plate" not alnum; rest valid
    p.write_text("a\nCAT\nDOGE\nbad-plate\n12345678\nok123\n")

    out = load_plates_from_text(str(p))

    # Lowercased, 2–7 chars, alnum only, sorted by (-len, alpha)
    assert out == ["ok123", "doge", "cat"]


def test_load_missing_file_exits(tmp_path):
    # Current implementation calls quit(); pytest sees this as SystemExit
    missing = tmp_path / "nope.txt"
    with pytest.raises(SystemExit):
        load_plates_from_text(str(missing))


def test_save_to_file_writes_csv_and_sorts(tmp_path):
    results = {"doge": "AVAILABLE", "cat": "NOT_AVAILABLE"}
    out = tmp_path / "dir" / "res.csv"

    save_to_file(results, str(out))
    assert out.exists()

    rows = list(csv.reader(out.open()))
    assert rows[0] == ["Plate", "Status"]
    # Sorted by (-len(plate), plate)
    assert rows[1:] == [["doge", "AVAILABLE"], ["cat", "NOT_AVAILABLE"]]


def test_save_to_file_forces_csv_extension(tmp_path):
    results = {"aa": "AVAILABLE"}
    out = tmp_path / "res.txt"
    save_to_file(results, str(out))
    csv_out = out.with_suffix(".csv")
    assert csv_out.exists()
    rows = list(csv.reader(csv_out.open()))
    assert rows[1] == ["aa", "AVAILABLE"]