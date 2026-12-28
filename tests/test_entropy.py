
import pytest

from app.core.entropy import (
    calculate_entropy,
    file_entropy
)


def test_empty_data():

    assert calculate_entropy(b"") == 0


def test_repeated_characters():

    assert calculate_entropy(b"AAAAAAAAAA") == 0


def test_normal_text():

    result = calculate_entropy(
        b"Hello, this is my cybersecurity project"
    )

    assert 0 < result < 7.5


def test_uniform_data():

    data = bytes(range(256)) * 100

    assert calculate_entropy(data) == pytest.approx(8.0)


def test_entropy_range():

    result = calculate_entropy(
        b"RDRS cybersecurity"
    )

    assert 0 <= result <= 8


def test_file_entropy(tmp_path):

    file = tmp_path / "sample.txt"

    file.write_bytes(b"AAAAAAAAAA")

    assert file_entropy(str(file)) == 0


def test_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):

        file_entropy(str(tmp_path / "missing.txt"))
