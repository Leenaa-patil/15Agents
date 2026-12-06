
import asyncio

from langgraph.graph import StateGraph, START, END

from tools.graph_state import ResearchState

from tools.collector import collect_sources
from tools.analyzer import analyze_source
from tools.comparison import compare_sources
from tools.gap_detector import plan_followup_searches

from tools.storage import (
    save_research_notes,
    save_comparison_report
)

from tools.report_generator import (
    generate_markdown_report,
    save_markdown_report
)


MAX_FOLLOWUP_ROUNDS = 2
INITIAL_RESULTS = 5
FOLLOWUP_RESULTS = 2
ANALYSIS_DELAY = 6


# =====================================================
# NODE 1: INITIAL SOURCE COLLECTION
# =====================================================

async def collect_initial(state: ResearchState):

    topic = state["research_topic"]

    print("\n========== INITIAL SOURCE COLLECTION ==========")

    sources = await collect_sources(
        topic,
        max_results=INITIAL_RESULTS
    )

    print("Initial sources collected:", len(sources))

    return {
        "sources": sources
    }


# =====================================================
# NODE 2: INITIAL SOURCE ANALYSIS
# =====================================================

async def analyze_initial(state: ResearchState):

    topic = state["research_topic"]
    sources = state["sources"]

    print("\n========== INITIAL SOURCE ANALYSIS ==========")

    notes = []

    for index, source in enumerate(sources, start=1):

        print(f"\nAnalyzing source {index}/{len(sources)}")
        print("Title:", source["title"])

        try:

            note = analyze_source(source, topic)
            notes.append(note)

            print("Evidence quality:", note.evidence_quality)
            print("Claims:", len(note.key_claims))

        except Exception as error:

            print("Analysis failed:", error)

        if index < len(sources):
            await asyncio.sleep(ANALYSIS_DELAY)

    if len(notes) < 2:
        raise ValueError(
            "Fewer than two sources were successfully analyzed."
        )

    save_research_notes(notes, topic)

    print("\nSuccessfully analyzed:", len(notes))

    return {
        "research_notes": notes
    }


# =====================================================
# NODE 3: COMPARE SOURCES
# =====================================================

def compare_research(state: ResearchState):

    print("\n========== COMPARING RESEARCH ==========")

    notes = state["research_notes"]
    topic = state["research_topic"]

    report = compare_sources(
        notes,
        topic
    )

    save_comparison_report(report)

    print("Shared findings:", len(report.shared_findings))
    print("Disagreements:", len(report.disagreements))
    print("Evidence gaps:", len(report.evidence_gaps))

    return {
        "comparison_report": report
    }


# =====================================================
# CONDITIONAL ROUTE: SHOULD WE SEARCH AGAIN?
# =====================================================

def decide_next_step(state: ResearchState):

    report = state["comparison_report"]

    current_iteration = state["iteration"]
    maximum_iterations = state["max_iterations"]

    if not report.evidence_gaps:
        print("\nNo remaining evidence gaps.")
        return "generate_report"

    if current_iteration >= maximum_iterations:
        print("\nMaximum follow-up rounds reached.")
        return "generate_report"

    print("\nEvidence gaps remain.")
    print("Moving to follow-up research.")

    return "plan_followup"


# =====================================================
# NODE 4: PLAN FOLLOW-UP SEARCHES
# =====================================================

def plan_followup(state: ResearchState):

    print("\n========== PLANNING FOLLOW-UP RESEARCH ==========")

    report = state["comparison_report"]
    topic = state["research_topic"]

    plan = plan_followup_searches(
        report,
        topic
    )

    queries = plan.queries[:3]

    print("Follow-up queries generated:", len(queries))

    for index, item in enumerate(queries, start=1):

        print(f"\nQuery {index}:")
        print(item.query)

    return {
        "followup_queries": queries,
        "iteration": state["iteration"] + 1
    }


# =====================================================
# CONDITIONAL ROUTE: ARE THERE QUERIES?
# =====================================================

def decide_after_planning(state: ResearchState):

    if not state.get("followup_queries"):
        print("\nNo useful follow-up queries generated.")
        return "generate_report"

    return "collect_followup"


# =====================================================
# NODE 5: COLLECT FOLLOW-UP SOURCES
# =====================================================

async def collect_followup(state: ResearchState):

    print("\n========== FOLLOW-UP SOURCE COLLECTION ==========")

    existing_urls = {
        note.url.rstrip("/")
        for note in state["research_notes"]
    }

    new_sources = []

    for index, item in enumerate(
        state["followup_queries"],
        start=1
    ):

        print(f"\nFollow-up search {index}")
        print("Query:", item.query)

        try:

            results = await collect_sources(
                item.query,
                max_results=FOLLOWUP_RESULTS
            )

            for source in results:

                url = source.get("url", "").rstrip("/")

                if not url or url in existing_urls:
                    continue

                existing_urls.add(url)
                new_sources.append(source)

        except Exception as error:

            print("Follow-up search failed:", error)

    print("\nNew unique sources:", len(new_sources))

    return {
        "sources": new_sources
    }


# =====================================================
# NODE 6: ANALYZE FOLLOW-UP SOURCES
# =====================================================

async def analyze_followup(state: ResearchState):

    print("\n========== ANALYZING FOLLOW-UP SOURCES ==========")

    topic = state["research_topic"]

    new_sources = state["sources"]
    existing_notes = state["research_notes"]

    new_notes = []

    for index, source in enumerate(new_sources, start=1):

        print(f"\nAnalyzing follow-up source {index}/{len(new_sources)}")
        print("Title:", source["title"])

        try:

            note = analyze_source(source, topic)
            new_notes.append(note)

            print("Evidence quality:", note.evidence_quality)

        except Exception as error:

            print("Analysis failed:", error)

        if index < len(new_sources):
            await asyncio.sleep(ANALYSIS_DELAY)

    all_notes = existing_notes + new_notes

    print("\nOriginal notes:", len(existing_notes))
    print("New notes:", len(new_notes))
    print("Total notes:", len(all_notes))

    if new_notes:
        save_research_notes(all_notes, topic)

    return {
        "research_notes": all_notes
    }


# =====================================================
# NODE 7: GENERATE FINAL REPORT
# =====================================================

def generate_final_report(state: ResearchState):

    print("\n========== GENERATING FINAL REPORT ==========")

    topic = state["research_topic"]
    notes = state["research_notes"]
    report = state["comparison_report"]

    markdown = generate_markdown_report(
        topic,
        notes,
        report
    )

    save_markdown_report(markdown)

    from tools.report_generator import REPORT_FILE

    print("\nFinal report generated successfully!")

    return {
        "report_path": str(REPORT_FILE)
    }


# =====================================================
# BUILD LANGGRAPH
# =====================================================

def build_research_graph():

    workflow = StateGraph(ResearchState)

    # Register nodes

    workflow.add_node("collect_initial", collect_initial)
    workflow.add_node("analyze_initial", analyze_initial)
    workflow.add_node("compare_research", compare_research)
    workflow.add_node("plan_followup", plan_followup)
    workflow.add_node("collect_followup", collect_followup)
    workflow.add_node("analyze_followup", analyze_followup)
    workflow.add_node("generate_report", generate_final_report)

    # Initial workflow

    workflow.add_edge(START, "collect_initial")

    workflow.add_edge(
        "collect_initial",
        "analyze_initial"
    )

    workflow.add_edge(
        "analyze_initial",
        "compare_research"
    )

    # Conditional gap detection loop

    workflow.add_conditional_edges(
        "compare_research",
        decide_next_step,
        {
            "plan_followup": "plan_followup",
            "generate_report": "generate_report"
        }
    )

    workflow.add_conditional_edges(
        "plan_followup",
        decide_after_planning,
        {
            "collect_followup": "collect_followup",
            "generate_report": "generate_report"
        }
    )

    workflow.add_conditional_edges(
        "collect_followup",
        lambda state: (
            "analyze_followup"
            if state.get("sources")
            else "generate_report"
        ),
        {
            "analyze_followup": "analyze_followup",
            "generate_report": "generate_report"
        }
    )

    workflow.add_edge(
        "analyze_followup",
        "compare_research"
    )

    workflow.add_edge(
        "generate_report",
        END
    )

    return workflow.compile()
