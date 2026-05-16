import csv
import pytest

from plate_checker.utils import expand_plates, load_plates_from_text, save_to_file


def test_load_filters_and_sorts(tmp_path):
    # Given a mixed input file
    p = tmp_path / "plates.txt"
    # "a" too short; "12345678" too long; "bad-plate" not alnum; rest valid
    p.write_text("a\nCAT\nDOGE\nbad-plate\n12345678\nok123\n")

    out = load_plates_from_text(str(p))

    # Lowercased, 2-7 chars, alnum only, sorted by (-len, alpha)
    assert out == ["ok123", "doge", "cat"]


def test_load_missing_file_raises_file_not_found(tmp_path):
    missing = tmp_path / "nope.txt"
    with pytest.raises(FileNotFoundError):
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


def test_expand_plates_generates_simple_substitutions():
    assert expand_plates(["easy"]) == [
        "345y",
        "34sy",
        "3a5y",
        "3asy",
        "e45y",
        "e4sy",
        "ea5y",
        "easy",
    ]


def test_expand_plates_deduplicates_and_sorts():
    assert expand_plates(["sea", "sea"]) == [
        "534",
        "53a",
        "5e4",
        "5ea",
        "s34",
        "s3a",
        "se4",
        "sea",
    ]


def test_expand_plates_normalizes_mixed_case_input():
    assert expand_plates(["Si"]) == ["51", "5i", "s1", "si"]
