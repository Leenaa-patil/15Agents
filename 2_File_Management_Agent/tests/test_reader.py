
import pytest

from core.reader import FileReader, FileReaderError
import pandas as pd
import pytest

from docx import Document
from pypdf import PdfWriter

from core.reader import FileReader, FileReaderError


def test_read_txt_file(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Hello File Management Agent!")

    reader = FileReader()
    result = reader.read_file(file)

    assert result.file_name == "sample.txt"
    assert result.extension == ".txt"
    assert result.content == "Hello File Management Agent!"
    assert len(result.content_hash) == 64


def test_missing_file():
    reader = FileReader()

    with pytest.raises(FileReaderError):
        reader.read_file("missing.txt")


def test_unsupported_file(tmp_path):
    file = tmp_path / "sample.exe"
    file.write_text("test")

    reader = FileReader()

    with pytest.raises(FileReaderError):
        reader.read_file(file)


def test_duplicate_content_hash(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"

    file1.write_text("Same content")
    file2.write_text("Same content")

    reader = FileReader()

    result1 = reader.read_file(file1)
    result2 = reader.read_file(file2)

    assert result1.content_hash == result2.content_hash

def test_empty_txt_file(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("")

    result = FileReader().read_file(file)

    assert result.content == ""
    assert result.file_size_bytes == 0


def test_uppercase_extension(tmp_path):
    file = tmp_path / "sample.TXT"
    file.write_text("Testing uppercase extension")

    result = FileReader().read_file(file)

    assert result.extension == ".txt"
    assert result.content == "Testing uppercase extension"


def test_directory_instead_of_file(tmp_path):
    reader = FileReader()

    with pytest.raises(FileReaderError):
        reader.read_file(tmp_path)


def test_corrupted_pdf(tmp_path):
    file = tmp_path / "corrupted.pdf"
    file.write_text("This is not a valid PDF")

    reader = FileReader()

    with pytest.raises(FileReaderError):
        reader.read_file(file)


def test_invalid_text_encoding(tmp_path):
    file = tmp_path / "invalid.txt"
    file.write_bytes(b"\xff\xfe\xfa")

    reader = FileReader()

    with pytest.raises(FileReaderError):
        reader.read_file(file)


def test_different_content_hash(tmp_path):
    file1 = tmp_path / "first.txt"
    file2 = tmp_path / "second.txt"

    file1.write_text("First content")
    file2.write_text("Second content")

    reader = FileReader()

    result1 = reader.read_file(file1)
    result2 = reader.read_file(file2)

    assert result1.content_hash != result2.content_hash

def test_read_csv_file(tmp_path):
    file_path = tmp_path / "students.csv"

    dataframe = pd.DataFrame({
        "Name": ["Aarav", "Riya"],
        "Marks": [90, 95],
    })

    dataframe.to_csv(file_path, index=False)

    result = FileReader().read_file(file_path)

    assert result.extension == ".csv"
    assert "Aarav" in result.content
    assert "Riya" in result.content
    assert "Marks" in result.content


def test_read_xlsx_file(tmp_path):
    file_path = tmp_path / "students.xlsx"

    dataframe = pd.DataFrame({
        "Name": ["Aarav", "Riya"],
        "Marks": [90, 95],
    })

    dataframe.to_excel(file_path, index=False)

    result = FileReader().read_file(file_path)

    assert result.extension == ".xlsx"
    assert "Aarav" in result.content
    assert "Riya" in result.content
    assert "Marks" in result.content


def test_read_docx_file(tmp_path):
    file_path = tmp_path / "notes.docx"

    document = Document()
    document.add_heading("Python Notes", level=1)
    document.add_paragraph("Python is a programming language.")
    document.save(file_path)

    result = FileReader().read_file(file_path)

    assert result.extension == ".docx"
    assert "Python Notes" in result.content
    assert "programming language" in result.content


def test_read_pdf_file(tmp_path):
    file_path = tmp_path / "notes.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    writer.write(str(file_path))

    result = FileReader().read_file(file_path)

    assert result.extension == ".pdf"
    assert isinstance(result.content, str)

