
import asyncio

from tools.storage import (
    load_research_notes,
    load_comparison_report,
    save_research_notes,
    save_comparison_report
)

from tools.gap_detector import plan_followup_searches
from tools.collector import collect_sources
from tools.analyzer import analyze_source
from tools.comparison import compare_sources


MAX_RESULTS_PER_QUERY = 2
ANALYSIS_DELAY_SECONDS = 6


async def main():

    print("\n========== LOADING EXISTING RESEARCH ==========")

    try:
        topic, existing_notes = load_research_notes()
        old_report = load_comparison_report()

    except FileNotFoundError as error:
        print(error)
        return

    print("Research topic:", topic)
    print("Existing analyzed sources:", len(existing_notes))
    print("Existing evidence gaps:", len(old_report.evidence_gaps))

    if not old_report.evidence_gaps:
        print("\nNo evidence gaps found. Follow-up search is unnecessary.")
        return

    # STEP 1: GENERATE FOLLOW-UP QUERIES

    print("\n========== DETECTING EVIDENCE GAPS ==========")

    try:
        search_plan = plan_followup_searches(
            old_report,
            topic
        )

    except Exception as error:
        print("Gap detection failed:", error)
        return

    if not search_plan.queries:
        print("No useful follow-up queries generated.")
        return

    print("\nGenerated follow-up queries:")

    for index, item in enumerate(search_plan.queries, start=1):

        print(f"\nQUERY {index}")
        print("Target gap:", item.target_gap)
        print("Search:", item.query)
        print("Reason:", item.rationale)

    # STEP 2: SEARCH FOR ADDITIONAL SOURCES

    print("\n========== FOLLOW-UP WEB SEARCH ==========")

    new_sources = []
    seen_urls = {
        note.url.rstrip("/")
        for note in existing_notes
    }

    for index, item in enumerate(search_plan.queries, start=1):

        print(f"\nSearching {index}/{len(search_plan.queries)}")
        print("Query:", item.query)

        try:

            results = await collect_sources(
                item.query,
                max_results=MAX_RESULTS_PER_QUERY
            )

            for source in results:

                url = source.get("url", "").rstrip("/")

                if not url or url in seen_urls:
                    print("Skipping duplicate or missing URL.")
                    continue

                seen_urls.add(url)
                new_sources.append(source)

        except Exception as error:
            print("Search failed:", error)

    print("\n========== FOLLOW-UP COLLECTION SUMMARY ==========")

    print("New unique sources collected:", len(new_sources))

    if not new_sources:
        print("No new sources collected. Existing research remains unchanged.")
        return

    # STEP 3: ANALYZE NEW SOURCES

    print("\n========== ANALYZING NEW SOURCES ==========")

    new_notes = []

    for index, source in enumerate(new_sources, start=1):

        print(f"\nAnalyzing new source {index}/{len(new_sources)}")
        print("Title:", source["title"])

        try:

            note = analyze_source(source, topic)
            new_notes.append(note)

            print("Evidence quality:", note.evidence_quality)
            print("Claims extracted:", len(note.key_claims))

        except Exception as error:
            print("Analysis failed:", error)

        if index < len(new_sources):
            print(f"Waiting {ANALYSIS_DELAY_SECONDS} seconds...")
            await asyncio.sleep(ANALYSIS_DELAY_SECONDS)

    if not new_notes:
        print("\nNo new sources could be analyzed.")
        print("Existing research remains unchanged.")
        return

    # STEP 4: COMBINE OLD AND NEW RESEARCH

    print("\n========== UPDATING RESEARCH NOTES ==========")

    all_notes = existing_notes + new_notes

    print("Original sources:", len(existing_notes))
    print("New analyzed sources:", len(new_notes))
    print("Total sources:", len(all_notes))

    save_research_notes(all_notes, topic)

    # STEP 5: COMPARE ALL SOURCES AGAIN

    print("\n========== RECOMPARING ALL SOURCES ==========")

    try:

        updated_report = compare_sources(
            all_notes,
            topic
        )

        save_comparison_report(updated_report)

    except Exception as error:
        print("Updated comparison failed:", error)
        print("The existing comparison report has been preserved.")
        return

    # STEP 6: DISPLAY UPDATED RESULTS

    print("\n========== UPDATED RESEARCH SUMMARY ==========")

    print("Total analyzed sources:", len(all_notes))
    print("Shared findings:", len(updated_report.shared_findings))
    print("Disagreements:", len(updated_report.disagreements))
    print("Remaining evidence gaps:", len(updated_report.evidence_gaps))

    print("\nUPDATED SYNTHESIS:")
    print(updated_report.overall_synthesis)

    print("\n========== GAP DETECTION COMPLETED ==========")


if __name__ == "__main__":
    asyncio.run(main())
