
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from tools.comparison_schemas import (
    ComparisonReport,
    FinalComparisonReport,
    FinalSharedFinding,
    FinalSourcePosition,
    FinalDisagreement,
    FinalEvidenceGap,
)

from tools.schemas import SourceNote


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")


MODEL_NAME = "openai/gpt-oss-120b"


def create_llm(max_tokens: int):

    return ChatGroq(
        model=MODEL_NAME,
        temperature=0,
        max_tokens=max_tokens,
        api_key=api_key
    )


def build_source_mapping(notes: list[SourceNote]):

    source_mapping = {}
    sources_text = ""

    for index, note in enumerate(notes, start=1):

        source_id = f"S{index}"

        source_mapping[source_id] = {
            "title": note.title,
            "url": note.url
        }

        sources_text += f"""
SOURCE ID: {source_id}

Summary:
{note.summary[:300]}

Study context:
{getattr(note, "study_context", "Not clearly specified")[:500]}

Important claims:
"""

        for claim in note.key_claims[:2]:

            sources_text += (
                f"- Claim: {claim.claim[:120]}\n"
                f"  Evidence: {claim.supporting_evidence[:150]}\n"
            )

        sources_text += f"""
Evidence quality:
{note.evidence_quality}

Author limitations:
{"; ".join(note.author_limitations[:1])}

Analyst observations:
{"; ".join(note.analyst_observations[:1])}

--------------------------------
"""

    return source_mapping, sources_text


def validate_source_ids(report: ComparisonReport, source_mapping: dict):

    valid_ids = set(source_mapping.keys())

    for finding in report.shared_findings:

        for source_id in finding.supporting_source_ids:

            if source_id not in valid_ids:
                raise ValueError(
                    f"Invalid source ID in shared finding: {source_id}"
                )

    for disagreement in report.disagreements:

        for position in disagreement.positions:

            if position.source_id not in valid_ids:
                raise ValueError(
                    f"Invalid source ID in disagreement: {position.source_id}"
                )

    for gap in report.evidence_gaps:

        for source_id in gap.relevant_source_ids:

            if source_id not in valid_ids:
                raise ValueError(
                    f"Invalid source ID in evidence gap: {source_id}"
                )


def resolve_source_ids(
    report: ComparisonReport,
    source_mapping: dict
) -> FinalComparisonReport:

    findings = []

    for finding in report.shared_findings:

        findings.append(
            FinalSharedFinding(
                finding=finding.finding,
                supporting_sources=[
                    source_mapping[source_id]["title"]
                    for source_id in finding.supporting_source_ids
                ],
                evidence_summary=finding.evidence_summary
            )
        )

    disagreements = []

    for disagreement in report.disagreements:

        positions = []

        for position in disagreement.positions:

            source = source_mapping[position.source_id]

            positions.append(
                FinalSourcePosition(
                    source_title=source["title"],
                    source_url=source["url"],
                    position=position.position
                )
            )

        disagreements.append(
            FinalDisagreement(
                topic=disagreement.topic,
                positions=positions
            )
        )

    gaps = []

    for gap in report.evidence_gaps:

        gaps.append(
            FinalEvidenceGap(
                question=gap.question,
                why_unanswered=gap.why_unanswered,
                relevant_sources=[
                    source_mapping[source_id]["title"]
                    for source_id in gap.relevant_source_ids
                ]
            )
        )

    return FinalComparisonReport(
        shared_findings=findings,
        disagreements=disagreements,
        evidence_gaps=gaps,
        overall_synthesis=report.overall_synthesis
    )


def run_comparison(
    sources_text: str,
    research_topic: str,
    max_tokens: int,
    max_findings: int,
    max_disagreements: int,
    max_gaps: int,
):

    llm = create_llm(max_tokens)

    structured_llm = llm.with_structured_output(
        ComparisonReport,
        method="json_schema",
        strict=True
    )

    prompt = f"""
You are a rigorous scientific evidence comparison analyst.

RESEARCH TOPIC:
{research_topic}

Your job is to evaluate the supplied research notes critically.
Do not simply combine similar-sounding claims.

TASK 1: SHARED FINDINGS

Identify findings supported by at least two sources.

Rules:

- Use source IDs only.
- Return at most {max_findings} findings.
- Consider the evidence quality of every supporting source.
- Prefer findings supported by strong or moderate evidence.
- Weak sources may provide context, but must be clearly qualified.
- Unsupported sources must never be treated as empirical confirmation.
- Repeated claims do not count as independent experimental validation.
- Do not treat multiple articles repeating the same original study as independent evidence.
- Distinguish measured results from opinions, proposals, and marketing claims.
- Preserve important differences in dataset, task, model, baseline, and evaluation method.
- Do not present a numerical improvement without its relevant study context.
- If statistical significance is not established, explicitly state that limitation.
- Do not generalize a result from one dataset or domain to all applications.
- If fewer than two credible sources support a finding, do not classify it as shared.

TASK 2: GENUINE DISAGREEMENTS

Identify genuine contradictions between sources.

Before identifying a disagreement, compare:

1. Research task.
2. Dataset or population.
3. Data modality.
4. Model or technique.
5. Baseline or comparator.
6. Evaluation metrics.
7. Validation method.
8. Statistical significance, where reported.

IMPORTANT:

- Different tasks do not automatically create disagreements.
- Different datasets do not automatically create disagreements.
- Different metrics must not be compared as if they measure the same thing.
- A study reporting better performance than one baseline is not automatically contradictory to a study using another baseline.
- A head-to-head comparison showing a small or statistically insignificant improvement must preserve that qualification.
- A study reporting a large improvement on another dataset does not invalidate the first study.
- Distinguish genuine contradictory results from differences caused by research context or methodology.
- If evidence is insufficient to establish comparability, do not label the results a disagreement.
- If no comparable contradictory findings exist, return an empty list.

Use source IDs only.
Return at most {max_disagreements} disagreements.

TASK 3: EVIDENCE GAPS

Identify important unanswered research questions.

Consider:

- Lack of external validation.
- Missing baseline comparisons.
- Limited dataset diversity.
- Missing statistical significance or confidence intervals.
- Unclear graph construction methods.
- Lack of interpretability evaluation.
- Missing real-world or prospective validation.
- Missing reproducibility details.
- Lack of independent replication.

IMPORTANT SCALABILITY CHECK:

For research involving GraphRAG or other graph-based retrieval systems, specifically investigate whether the supplied sources evaluate:

1. Graph construction time and computational cost.
2. Memory and storage requirements.
3. Indexing and graph update overhead.
4. Query latency as dataset size increases.
5. Throughput under concurrent workloads.
6. Total operating cost compared with conventional vector RAG.
7. Performance on substantially larger and more diverse datasets.

If the sources do not provide sufficient evidence about scalability, identify this as an evidence gap.

Do not claim that a system is scalable merely because it performs well on a small benchmark.

Use source IDs only.
Return at most {max_gaps} gaps.

TASK 4: OVERALL SYNTHESIS

Summarize the combined evidence in no more than 60 words.

The synthesis must:

- Describe what the evidence supports.
- Distinguish promising results from established conclusions.
- Mention important differences in results across studies.
- Include statistical limitations where relevant.
- Avoid claiming universal superiority.
- Mention major unresolved evidence gaps.
- Avoid unsupported numerical claims.
- Use cautious language when evidence quality is weak or moderate.

For example, prefer:
"Some studies report improvements, but results vary across tasks and evaluation methods."

Avoid:
"Research proves that the approach is always more accurate."

IMPORTANT RULES:

- Use only the supplied research notes.
- Never invent facts, evidence or source IDs.
- Use ONLY IDs explicitly provided in the source notes.
- Never output source titles or URLs.
- Consider evidence quality when evaluating findings.
- Do not treat unsupported claims as established facts.
- Do not overstate the strength of the available research.
- Do not assume the absence of evidence means evidence of absence.
- Keep every field concise.
- Always include all required output fields.

SOURCE NOTES:

{sources_text}
"""

    return structured_llm.invoke(prompt)


def compare_sources(
    research_notes: list[SourceNote],
    research_topic: str
) -> FinalComparisonReport:

    if len(research_notes) < 2:
        raise ValueError("At least two analyzed sources are required.")

    source_mapping, sources_text = build_source_mapping(
        research_notes
    )

    print(
        f"Comparing {len(source_mapping)} sources using short IDs."
    )

    try:

        print("Running primary comparison...")

        report = run_comparison(
            sources_text=sources_text,
            research_topic=research_topic,
            max_tokens=4096,
            max_findings=4,
            max_disagreements=3,
            max_gaps=4
        )

        validate_source_ids(report, source_mapping)

    except Exception as error:

        error_text = str(error).lower()

        retryable = any(
            term in error_text
            for term in [
                "json_validate_failed",
                "max completion tokens",
                "truncated",
                "missing required content",
                "invalid source id"
            ]
        )

        if not retryable:
            raise

        print("\nPrimary comparison failed.")
        print("Retrying with stricter output limits...")

        report = run_comparison(
            sources_text=sources_text,
            research_topic=research_topic,
            max_tokens=4096,
            max_findings=2,
            max_disagreements=2,
            max_gaps=2
        )

        validate_source_ids(report, source_mapping)

    resolved_report = resolve_source_ids(
        report,
        source_mapping
    )

    return resolved_report
