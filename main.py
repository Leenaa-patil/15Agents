
import asyncio

from tools.graph import build_research_graph


async def main():

    topic = input("\nEnter your research topic: ").strip()

    if not topic:
        print("Please enter a research topic.")
        return

    app = build_research_graph()

    initial_state = {
        "research_topic": topic,
        "sources": [],
        "research_notes": [],
        "iteration": 0,
        "max_iterations": 2,
        "followup_queries": []
    }

    print("\n====================================")
    print("       AI RESEARCH ASSISTANT")
    print("====================================")

    try:

        final_state = await app.ainvoke(initial_state)

        print("\n====================================")
        print("       RESEARCH COMPLETED")
        print("====================================")

        print("Topic:", final_state["research_topic"])
        print("Sources analyzed:", len(final_state["research_notes"]))
        print("Follow-up rounds:", final_state["iteration"])

        print(
            "Remaining evidence gaps:",
            len(final_state["comparison_report"].evidence_gaps)
        )

        print("Report:", final_state["report_path"])

    except Exception as error:

        print("\nResearch workflow failed:")
        print(error)


if __name__ == "__main__":
    asyncio.run(main())
