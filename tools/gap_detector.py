
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from tools.gap_schemas import GapSearchPlan
from tools.comparison_schemas import ComparisonReport


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    max_tokens=1024,
    api_key=api_key
)


structured_llm = llm.with_structured_output(
    GapSearchPlan,
    method="json_schema",
    strict=True
)


MAX_FOLLOWUP_QUERIES = 3


def plan_followup_searches(
    report: ComparisonReport,
    research_topic: str
) -> GapSearchPlan:

    if not report.evidence_gaps:
        return GapSearchPlan(queries=[])

    gaps_text = ""

    for index, gap in enumerate(report.evidence_gaps, start=1):

        gaps_text += f"""
GAP {index}

Question:
{gap.question}

Why unanswered:
{gap.why_unanswered}

Relevant sources:
{", ".join(gap.relevant_sources)}

--------------------------------
"""

    prompt = f"""
You are an intelligent research planning agent.

Your job is to identify what additional information is needed
to address the evidence gaps in an existing research report.

RESEARCH TOPIC:
{research_topic}

EXISTING EVIDENCE GAPS:

{gaps_text}

YOUR TASK:

Generate targeted web search queries to investigate these gaps.

RULES:

1. Generate at most {MAX_FOLLOWUP_QUERIES} queries.
2. Prioritize the most important evidence gaps.
3. Prefer peer-reviewed research papers, clinical studies,
   systematic reviews, benchmarks, and credible technical reports.
4. Prefer searches that can uncover measurable experimental evidence.
5. Avoid vague searches such as "GraphRAG healthcare".
6. Search for specific evidence, comparisons, measurements,
   limitations, and real-world evaluations.
7. Each query should address a meaningful research question.
8. Do not claim that a gap has been solved just because you
   generated a search query.
9. Do not generate duplicate or nearly identical queries.
10. If there are no useful follow-up searches, return an empty list.

EXAMPLE OF A GOOD QUERY:

"GraphRAG versus standard RAG clinical question answering
diagnostic accuracy benchmark evaluation"

Return only the structured search plan.
"""

    result = structured_llm.invoke(prompt)

    # Enforce our query limit even if the model returns more.
    result.queries = result.queries[:MAX_FOLLOWUP_QUERIES]

    return result

