"""Tests for document parsers."""

from pathlib import Path

from write_like_me.parsers import find_samples, parse_file

FIXTURES = Path(__file__).parent / "fixtures"


def test_text_parser():
    text = parse_file(FIXTURES / "sample.txt")
    assert "coffee" in text.lower()
    assert len(text) > 100


def test_find_samples_file():
    files = find_samples(FIXTURES / "sample.txt")
    assert len(files) == 1
    assert files[0].name == "sample.txt"


def test_find_samples_directory():
    files = find_samples(FIXTURES)
    assert any(f.name == "sample.txt" for f in files)


def test_unsupported_extension(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("a,b,c")
    files = find_samples(f)
    assert files == []
