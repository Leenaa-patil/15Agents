
import pytest

from core.renamer import FileRenamer, FileRenamerError


def test_basic_filename():
    renamer = FileRenamer()

    result = renamer.generate_name(
        "IMG_001.PDF",
        "Python Programming Notes",
    )

    assert result == "python_programming_notes.pdf"


def test_invalid_characters():
    renamer = FileRenamer()

    result = renamer.generate_name(
        "report.txt",
        "Report: Final/Version",
    )

    assert result == "report_finalversion.txt"


def test_empty_filename():
    renamer = FileRenamer()

    with pytest.raises(FileRenamerError):
        renamer.generate_name("report.txt", "   ")


def test_reserved_windows_name():
    renamer = FileRenamer()

    result = renamer.generate_name(
        "document.txt",
        "CON",
    )

    assert result == "file_con.txt"


def test_filename_length():
    renamer = FileRenamer()

    result = renamer.generate_name(
        "document.pdf",
        "a" * 200,
    )

    assert len(result) <= renamer.MAX_FILENAME_LENGTH


def test_collision_resolution(tmp_path):
    renamer = FileRenamer()

    (tmp_path / "report.pdf").touch()
    (tmp_path / "report_1.pdf").touch()

    result = renamer.resolve_collision(
        tmp_path,
        "report.pdf",
    )

    assert result.name == "report_2.pdf"


def test_no_collision(tmp_path):
    renamer = FileRenamer()

    result = renamer.resolve_collision(
        tmp_path,
        "report.pdf",
    )

    assert result.name == "report.pdf"
