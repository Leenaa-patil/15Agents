
import shutil
import re
from pathlib import Path

from tools.storage import (
    NOTES_FILE,
    load_research_notes,
    save_research_notes,
)
from tools.collector import normalize_url, normalize_title


def clean_title(title: str) -> str:
    """Remove common publisher prefixes before title comparison."""

    title = re.sub(
        r"^(frontiers|pubmed)\s*\|\s*",
        "",
        title,
        flags=re.IGNORECASE
    )

    return normalize_title(title)


def main():

    print("\n========== CLEANING SAVED RESEARCH NOTES ==========\n")

    # Load existing research.
    topic, notes = load_research_notes()

    print("Research topic:", topic)
    print("Original notes:", len(notes))

    # Create a backup before making changes.
    backup_file = Path(NOTES_FILE).with_name(
        "research_notes_backup.json"
    )

    shutil.copy2(NOTES_FILE, backup_file)

    print("Backup created:", backup_file)

    seen_urls = set()
    seen_titles = set()

    unique_notes = []

    for note in notes:

        normalized_url = normalize_url(note.url)
        normalized_title = clean_title(note.title)

        if (
            (normalized_url and normalized_url in seen_urls)
            or (normalized_title and normalized_title in seen_titles)
        ):
            print("Duplicate removed:", note.title)
            continue

        if normalized_url:
            seen_urls.add(normalized_url)

        if normalized_title:
            seen_titles.add(normalized_title)

        unique_notes.append(note)

    # Save only after the complete cleaning pass.
    save_research_notes(unique_notes, topic)

    print("\n========== CLEANING SUMMARY ==========")
    print("Original notes:", len(notes))
    print("Unique notes:", len(unique_notes))
    print("Duplicates removed:", len(notes) - len(unique_notes))
    print("Backup preserved:", backup_file)
    print("\nCleaning completed successfully!")


if __name__ == "__main__":
    main()
