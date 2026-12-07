
import re
import unicodedata
from pathlib import Path


class FileRenamerError(Exception):
    """Raised when a filename cannot be generated safely."""


class FileRenamer:
    """Generate safe, descriptive filenames."""

    MAX_FILENAME_LENGTH = 120

    INVALID_CHARACTERS = r'[<>:"/\\|?*\x00-\x1f]'

    WINDOWS_RESERVED_NAMES = {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }

    def generate_name(
        self,
        original_path: str | Path,
        suggested_name: str,
    ) -> str:
        """Generate a sanitized filename without moving the file."""

        path = Path(original_path)

        if not suggested_name or not suggested_name.strip():
            raise FileRenamerError(
                "Suggested filename cannot be empty."
            )

        extension = path.suffix.lower()

        name = unicodedata.normalize(
            "NFKC",
            suggested_name.strip(),
        )

        name = re.sub(
            self.INVALID_CHARACTERS,
            "",
            name,
        )

        name = re.sub(r"\s+", "_", name)
        name = re.sub(r"_+", "_", name)
        name = name.strip(" ._-").lower()

        if not name:
            raise FileRenamerError(
                "Suggested filename is invalid after sanitization."
            )

        if name.split(".")[0].upper() in self.WINDOWS_RESERVED_NAMES:
            name = f"file_{name}"

        max_name_length = (
            self.MAX_FILENAME_LENGTH - len(extension)
        )

        if max_name_length <= 0:
            raise FileRenamerError(
                "File extension is too long."
            )

        name = name[:max_name_length].rstrip(" ._-")

        if not name:
            raise FileRenamerError(
                "Filename is empty after length validation."
            )

        return f"{name}{extension}"

    def resolve_collision(
        self,
        destination: str | Path,
        filename: str,
    ) -> Path:
        """Find a non-existing destination without overwriting files."""

        destination = Path(destination)

        candidate = destination / filename

        if not candidate.exists():
            return candidate

        stem = candidate.stem
        extension = candidate.suffix
        counter = 1

        while True:
            new_name = f"{stem}_{counter}{extension}"
            candidate = destination / new_name

            if not candidate.exists():
                return candidate

            counter += 1
