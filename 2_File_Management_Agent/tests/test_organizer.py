
import pytest
from pathlib import Path

from core.organizer import FileOrganizer, FileOrganizerError


@pytest.fixture
def organizer(tmp_path):
    return FileOrganizer(
        output_directory=tmp_path / "output",
        log_directory=tmp_path / "logs",
    )


def test_dry_run_does_not_move_file(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("Important document")

    result = organizer.organize_file(
        source,
        "Academic",
        "python_notes.txt",
        dry_run=True,
    )

    assert result["status"] == "preview"
    assert source.exists()
    assert not organizer.output_directory.exists()


def test_successful_file_organization(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("Python programming notes")

    result = organizer.organize_file(
        source,
        "Academic",
        "python_notes.txt",
        dry_run=False,
    )

    destination = organizer.output_directory / "Academic" / "python_notes.txt"

    assert result["status"] == "success"
    assert not source.exists()
    assert destination.exists()
    assert destination.read_text() == "Python programming notes"


def test_collision_handling(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("New document")

    destination_folder = (
        organizer.output_directory / "Academic"
    )
    destination_folder.mkdir(parents=True)

    (destination_folder / "notes.txt").write_text(
        "Existing document"
    )

    result = organizer.organize_file(
        source,
        "Academic",
        "notes.txt",
        dry_run=False,
    )

    assert result["status"] == "success"
    assert result["destination"].endswith("notes_1.txt")


def test_missing_source_rejected(organizer):
    with pytest.raises(FileOrganizerError):
        organizer.organize_file(
            "missing.txt",
            "Academic",
            "notes.txt",
        )


def test_invalid_category_rejected(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("Test")

    with pytest.raises(FileOrganizerError):
        organizer.organize_file(
            source,
            "../outside",
            "notes.txt",
        )


def test_transaction_log_created(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("Test transaction")

    organizer.organize_file(
        source,
        "Academic",
        "notes.txt",
        dry_run=False,
    )

    assert organizer.transaction_log.exists()

    log_content = organizer.transaction_log.read_text(
        encoding="utf-8"
    )

    assert "input.txt" in log_content
    assert "notes.txt" in log_content

def test_successful_rollback(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("Important document")

    result = organizer.organize_file(
        source,
        "Academic",
        "important_notes.txt",
        dry_run=False,
    )

    rollback = organizer.rollback_file(
        source,
        result["destination"],
        result["sha256"],
    )

    assert rollback["status"] == "rolled_back"
    assert source.exists()
    assert source.read_text() == "Important document"
    assert not Path(result["destination"]).exists()


def test_rollback_hash_mismatch(tmp_path, organizer):
    source = tmp_path / "input.txt"
    source.write_text("Original content")

    result = organizer.organize_file(
        source,
        "Academic",
        "notes.txt",
        dry_run=False,
    )

    destination = Path(result["destination"])
    destination.write_text("Modified content")

    with pytest.raises(FileOrganizerError):
        organizer.rollback_file(
            source,
            destination,
            result["sha256"],
        )


def test_rollback_does_not_overwrite_original(
    tmp_path,
    organizer,
):
    source = tmp_path / "input.txt"
    source.write_text("Original content")

    result = organizer.organize_file(
        source,
        "Academic",
        "notes.txt",
        dry_run=False,
    )

    source.write_text("Different content")

    with pytest.raises(FileOrganizerError):
        organizer.rollback_file(
            source,
            result["destination"],
            result["sha256"],
        )

    assert source.read_text() == "Different content"


def test_rollback_outside_output_rejected(
    tmp_path,
    organizer,
):
    source = tmp_path / "input.txt"
    source.write_text("Original content")

    with pytest.raises(FileOrganizerError):
        organizer.rollback_file(
            source,
            tmp_path / "outside.txt",
            "invalid_hash",
        )
