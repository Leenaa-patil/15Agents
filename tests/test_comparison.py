
import asyncio

from tools.collector import collect_sources
from tools.analyzer import analyze_source
from tools.comparison import compare_sources

from tools.storage import (
    save_research_notes,
    save_comparison_report
)


async def main():

    topic = "Graph RAG applications in healthcare"

    print("\n========== COLLECTING SOURCES ==========")

    sources = await collect_sources(topic)

    if not sources:
        print("No sources collected.")
        return

    print(f"\nCollected {len(sources)} sources.")

    research_notes = []

    print("\n========== ANALYZING SOURCES ==========")

    for index, source in enumerate(sources, start=1):

        print(f"\nAnalyzing {index}/{len(sources)}")
        print("Title:", source["title"])

        try:
            note = analyze_source(source, topic)

            research_notes.append(note)

            print("Evidence quality:", note.evidence_quality)
            print("Claims extracted:", len(note.key_claims))

        except Exception as error:
            print("Analysis failed:", error)

        # Wait between API calls to reduce rate-limit errors
        if index < len(sources):
            print("Waiting 6 seconds...")
            await asyncio.sleep(6)

    print("\n========== ANALYSIS SUMMARY ==========")

    print("Sources collected:", len(sources))
    print("Sources analyzed:", len(research_notes))

    if len(research_notes) < 2:
        print("Not enough analyzed sources for comparison.")
        return

    # SAVE RESEARCH NOTES
    print("\n========== SAVING RESEARCH NOTES ==========")

    save_research_notes(research_notes, topic)

    print("\n========== COMPARING SOURCES ==========")

    try:

        report = compare_sources(
            research_notes,
            topic
        )

        # SAVE COMPARISON REPORT
        print("\n========== SAVING COMPARISON REPORT ==========")

        save_comparison_report(report)

        print("\n========== COMPARISON REPORT ==========")

        print("\nSHARED FINDINGS:")

        if report.shared_findings:

            for finding in report.shared_findings:

                print("\nFinding:", finding.finding)

                print("Supporting sources:")

                for source in finding.supporting_sources:
                    print("-", source)

                print("Evidence:", finding.evidence_summary)

        else:
            print("No shared findings identified.")

        print("\nDISAGREEMENTS:")

        if report.disagreements:

            for disagreement in report.disagreements:

                print("\nTopic:", disagreement.topic)

                for position in disagreement.positions:

                    print("\nSource:", position.source_title)
                    print("URL:", position.source_url)
                    print("Position:", position.position)

        else:
            print("No genuine disagreements identified.")

        print("\nEVIDENCE GAPS:")

        if report.evidence_gaps:

            for gap in report.evidence_gaps:

                print("\nQuestion:", gap.question)
                print("Why unanswered:", gap.why_unanswered)

                print("Relevant sources:")

                for source in gap.relevant_sources:
                    print("-", source)

        else:
            print("No major evidence gaps identified.")

        print("\nOVERALL SYNTHESIS:")
        print(report.overall_synthesis)

        print("\nPipeline completed successfully!")

    except Exception as error:
        print("\nComparison failed:", error)


if __name__ == "__main__":
    asyncio.run(main())
