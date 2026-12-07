
import hashlib
import json
import os
import shutil
import tempfile

from datetime import datetime, timezone
from pathlib import Path

from core.renamer import FileRenamer


class FileOrganizerError(Exception):
    """Raised when a file organization operation fails."""


class FileOrganizer:
    """Safely organize files into categorized directories."""

    ALLOWED_CATEGORIES = {
        "Academic",
        "Finance",
        "Professional",
        "Projects",
        "Personal",
        "Other",
        "Needs_Review",
    }

    def __init__(
        self,
        output_directory: str | Path,
        log_directory: str | Path,
    ):
        self.output_directory = Path(output_directory).resolve()
        self.log_directory = Path(log_directory).resolve()

        self.renamer = FileRenamer()

        self.transaction_log = (
            self.log_directory / "transactions.jsonl"
        )

    @staticmethod
    def _calculate_hash(path: Path) -> str:
        """Calculate SHA-256 using chunked file reading."""

        digest = hashlib.sha256()

        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(8192), b""):
                digest.update(chunk)

        return digest.hexdigest()

    def _write_transaction(self, record: dict) -> None:
        """Append a transaction record to the JSONL log."""

        self.log_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        with self.transaction_log.open(
            "a",
            encoding="utf-8",
        ) as log_file:
            log_file.write(json.dumps(record) + "\n")
            log_file.flush()
            os.fsync(log_file.fileno())

    def organize_file(
        self,
        source_path: str | Path,
        category: str,
        filename: str,
        dry_run: bool = True,
    ) -> dict:
        """Organize one file with verification and transaction logging."""

        source = Path(source_path).resolve()

        # Validate source.
        if not source.exists() or not source.is_file():
            raise FileOrganizerError(
                f"Source file does not exist: {source}"
            )

        # Prevent organizing files already inside output.
        if (
            source == self.output_directory
            or self.output_directory in source.parents
        ):
            raise FileOrganizerError(
                "Source must not be inside the output directory."
            )

        # Validate category against application taxonomy.
        if category not in self.ALLOWED_CATEGORIES:
            raise FileOrganizerError(
                f"Invalid category directory: {category}"
            )

        # Validate filename as a single path component.
        if (
            not filename
            or Path(filename).name != filename
            or filename in {".", ".."}
            or "/" in filename
            or "\\" in filename
        ):
            raise FileOrganizerError(
                f"Invalid destination filename: {filename}"
            )

        destination_directory = (
            self.output_directory / category
        )

        safe_filename = self.renamer.generate_name(
            source,
            Path(filename).stem,
        )

        destination = self.renamer.resolve_collision(
            destination_directory,
            safe_filename,
        )

        # Preview without modifying files.
        if dry_run:
            return {
                "status": "preview",
                "source": str(source),
                "destination": str(destination),
            }

        source_hash = self._calculate_hash(source)
        copied = False

        try:
            destination_directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            if destination.exists():
                raise FileOrganizerError(
                    "Destination already exists."
                )

            shutil.copy2(source, destination)
            copied = True

            destination_hash = self._calculate_hash(
                destination
            )

            if source_hash != destination_hash:
                raise FileOrganizerError(
                    "File verification failed. "
                    "Source and copy differ."
                )

            transaction = {
                "event": "organize",
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),
                "source": str(source),
                "destination": str(destination),
                "sha256": source_hash,
            }

            self._write_transaction(transaction)

            # Remove original only after verified copy and logging.
            source.unlink()

            return {
                "status": "success",
                "source": str(source),
                "destination": str(destination),
                "sha256": source_hash,
            }

        except Exception as error:

            # Remove the copy only if the original still exists.
            if (
                copied
                and source.exists()
                and destination.exists()
            ):
                destination.unlink()

            if isinstance(error, FileOrganizerError):
                raise

            raise FileOrganizerError(
                f"Organization failed: {error}"
            ) from error

    def rollback_file(
        self,
        source_path: str | Path,
        destination_path: str | Path,
        expected_hash: str,
    ) -> dict:
        """Safely restore an organized file to its original location."""

        source = Path(source_path).resolve()
        destination = Path(destination_path).resolve()

        # Destination must be inside the managed output directory.
        if (
            destination == self.output_directory
            or self.output_directory not in destination.parents
        ):
            raise FileOrganizerError(
                "Destination is outside the managed output directory."
            )

        if not destination.is_file():
            raise FileOrganizerError(
                "Organized file does not exist."
            )

        # Validate expected hash.
        if (
            len(expected_hash) != 64
            or any(
                char not in "0123456789abcdefABCDEF"
                for char in expected_hash
            )
        ):
            raise FileOrganizerError(
                "Invalid SHA-256 hash."
            )

        # Verify organized copy.
        if self._calculate_hash(destination) != expected_hash:
            raise FileOrganizerError(
                "Destination hash mismatch. Rollback aborted."
            )

        # If original already exists, preserve it.
        if source.exists():

            if not source.is_file():
                raise FileOrganizerError(
                    "Original source path is not a regular file."
                )

            if self._calculate_hash(source) != expected_hash:
                raise FileOrganizerError(
                    "Original path contains different data. "
                    "Rollback aborted."
                )

            destination.unlink()

            self._write_transaction({
                "event": "rollback",
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),
                "source": str(source),
                "destination": str(destination),
                "sha256": expected_hash,
                "status": "already_restored",
            })

            return {
                "status": "already_restored",
                "restored_path": str(source),
            }

        source.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        # Create a temporary file in the original directory.
        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{source.name}.",
            suffix=".rollback.tmp",
            dir=source.parent,
        )

        os.close(file_descriptor)

        temporary_path = Path(temporary_name)

        try:
            shutil.copy2(
                destination,
                temporary_path,
            )

            # Verify temporary copy before restoration.
            if self._calculate_hash(temporary_path) != expected_hash:
                raise FileOrganizerError(
                    "Restored file verification failed."
                )

            # Create source without overwriting an existing file.
            os.link(temporary_path, source)

            # Delete organized copy only after restoration.
            destination.unlink()

            self._write_transaction({
                "event": "rollback",
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),
                "source": str(source),
                "destination": str(destination),
                "sha256": expected_hash,
                "status": "rolled_back",
            })

            return {
                "status": "rolled_back",
                "restored_path": str(source),
            }

        except FileOrganizerError:
            raise

        except Exception as error:
            raise FileOrganizerError(
                f"Rollback failed: {error}"
            ) from error

        finally:
            if temporary_path.exists():
                temporary_path.unlink()
