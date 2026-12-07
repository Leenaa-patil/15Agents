
import hashlib
from pathlib import Path

import pandas as pd
from docx import Document
from pypdf import PdfReader

from schemas.file_schema import FileReadResult


class FileReaderError(Exception):
    """Raised when a file cannot be read or processed."""


class FileReader:
    """Extract text and metadata from supported file formats."""

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".txt",
        ".csv",
        ".xlsx",
    }

    def read_file(self, file_path: str | Path) -> FileReadResult:
        """
        Read a file and return its extracted content and metadata.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileReaderError(f"File not found: {path}")

        if not path.is_file():
            raise FileReaderError(f"Not a regular file: {path}")

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise FileReaderError(
                f"Unsupported file format: {extension}"
            )

        try:
            content = self._extract_content(path, extension)

            return FileReadResult(
                file_name=path.name,
                file_path=str(path.resolve()),
                extension=extension,
                file_size_bytes=path.stat().st_size,
                content=content,
                content_hash=self._calculate_hash(path),
            )

        except FileReaderError:
            raise

        except Exception as error:
            raise FileReaderError(
                f"Failed to read {path.name}: {error}"
            ) from error

    def _extract_content(
        self,
        path: Path,
        extension: str,
    ) -> str:
        """Dispatch extraction to the appropriate reader."""

        extractors = {
            ".pdf": self._read_pdf,
            ".docx": self._read_docx,
            ".txt": self._read_txt,
            ".csv": self._read_csv,
            ".xlsx": self._read_xlsx,
        }

        return extractors[extension](path)

    def _read_pdf(self, path: Path) -> str:
        reader = PdfReader(str(path))

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    def _read_docx(self, path: Path) -> str:
        document = Document(str(path))

        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    def _read_txt(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def _read_csv(self, path: Path) -> str:
        dataframe = pd.read_csv(path)

        return dataframe.to_string(index=False)

    def _read_xlsx(self, path: Path) -> str:
        dataframe = pd.read_excel(path)

        return dataframe.to_string(index=False)

    def _calculate_hash(self, path: Path) -> str:
        """Calculate SHA-256 hash without loading the entire file."""

        sha256 = hashlib.sha256()

        with path.open("rb") as file:
            for chunk in iter(
                lambda: file.read(8192),
                b"",
            ):
                sha256.update(chunk)

        return sha256.hexdigest()
