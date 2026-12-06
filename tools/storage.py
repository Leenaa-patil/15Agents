
import json
from pathlib import Path

from tools.schemas import SourceNote
from tools.comparison_schemas import FinalComparisonReport


# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

NOTES_FILE = DATA_DIR / "research_notes.json"
COMPARISON_FILE = DATA_DIR / "comparison_report.json"


# ==========================================
# SAVE RESEARCH NOTES
# ==========================================

def save_research_notes(
    notes: list[SourceNote],
    research_topic: str
):
    data = {
        "research_topic": research_topic,
        "notes": [
            note.model_dump(mode="json")
            for note in notes
        ]
    }

    with open(NOTES_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    print(f"Research notes saved to: {NOTES_FILE}")


# ==========================================
# LOAD RESEARCH NOTES
# ==========================================

def load_research_notes() -> tuple[str, list[SourceNote]]:

    if not NOTES_FILE.exists():
        raise FileNotFoundError(
            f"Research notes not found: {NOTES_FILE}"
        )

    with open(NOTES_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    research_topic = data["research_topic"]

    notes = [
        SourceNote.model_validate(note)
        for note in data["notes"]
    ]

    return research_topic, notes


# ==========================================
# SAVE COMPARISON REPORT
# ==========================================

def save_comparison_report(
    report: FinalComparisonReport
):

    with open(COMPARISON_FILE, "w", encoding="utf-8") as file:
        json.dump(
            report.model_dump(mode="json"),
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"Comparison report saved to: {COMPARISON_FILE}")


# ==========================================
# LOAD COMPARISON REPORT
# ==========================================

def load_comparison_report() -> FinalComparisonReport:

    if not COMPARISON_FILE.exists():
        raise FileNotFoundError(
            f"Comparison report not found: {COMPARISON_FILE}"
        )

    with open(COMPARISON_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return FinalComparisonReport.model_validate(data)
