
from tools.storage import (
    load_research_notes,
    save_comparison_report
)

from tools.comparison import compare_sources


def main():

    print("\n========== LOADING SAVED NOTES ==========")

    try:
        topic, research_notes = load_research_notes()

    except FileNotFoundError as error:
        print(error)
        return

    print("Research topic:", topic)
    print("Loaded notes:", len(research_notes))

    for note in research_notes:
        print("-", note.title)

    if len(research_notes) < 2:
        print("Not enough notes for comparison.")
        return

    print("\n========== RUNNING COMPARISON ==========")

    try:
        report = compare_sources(research_notes, topic)

        print("\n========== SAVING REPORT ==========")

        save_comparison_report(report)

        print("\nShared findings:", len(report.shared_findings))
        print("Disagreements:", len(report.disagreements))
        print("Evidence gaps:", len(report.evidence_gaps))

        print("\nOVERALL SYNTHESIS:")
        print(report.overall_synthesis)

        print("\nComparison completed successfully!")

    except Exception as error:
        print("Comparison failed:", error)


if __name__ == "__main__":
    main()
