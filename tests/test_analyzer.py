
import asyncio

from tools.collector import collect_sources
from tools.analyzer import analyze_source


async def main():

    topic = "Graph RAG applications in healthcare"

    print("\nCOLLECTING SOURCES...")

    sources = await collect_sources(topic)

    if not sources:
        print("No sources collected.")
        return

    print(f"\nCollected {len(sources)} sources.")
    print("\nSTARTING ANALYSIS...")

    research_notes = []

    for index, source in enumerate(sources, start=1):

        print(f"\nAnalyzing source {index}/{len(sources)}")
        print("Title:", source["title"])

        try:
            note = analyze_source(source, topic)
            research_notes.append(note)

            print("Evidence quality:", note.evidence_quality)
            print("Claims extracted:", len(note.key_claims))

        except Exception as error:
            print("Analysis failed:", error)

    print("\n========== FINAL SUMMARY ==========")

    print("Sources collected:", len(sources))
    print("Sources analyzed:", len(research_notes))

    for note in research_notes:

        print("\nTITLE:", note.title)
        print("EVIDENCE QUALITY:", note.evidence_quality)

        print("\nANALYST OBSERVATIONS:")
        for observation in note.analyst_observations:
            print("-", observation)

    print("\nAnalysis complete!")


if __name__ == "__main__":
    asyncio.run(main())
