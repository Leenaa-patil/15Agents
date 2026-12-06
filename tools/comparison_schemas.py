
from pydantic import BaseModel, Field


# Schema used by Groq.
# The LLM returns short source IDs.

class SharedFinding(BaseModel):
    finding: str
    supporting_source_ids: list[str]
    evidence_summary: str


class SourcePosition(BaseModel):
    source_id: str
    position: str


class Disagreement(BaseModel):
    topic: str
    positions: list[SourcePosition]


class EvidenceGap(BaseModel):
    question: str
    why_unanswered: str
    relevant_source_ids: list[str]


class ComparisonReport(BaseModel):
    shared_findings: list[SharedFinding]
    disagreements: list[Disagreement]
    evidence_gaps: list[EvidenceGap]
    overall_synthesis: str


# Human-readable schema used by the report generator
# and JSON storage.

class FinalSharedFinding(BaseModel):
    finding: str
    supporting_sources: list[str]
    evidence_summary: str


class FinalSourcePosition(BaseModel):
    source_title: str
    source_url: str
    position: str


class FinalDisagreement(BaseModel):
    topic: str
    positions: list[FinalSourcePosition]


class FinalEvidenceGap(BaseModel):
    question: str
    why_unanswered: str
    relevant_sources: list[str]


class FinalComparisonReport(BaseModel):
    shared_findings: list[FinalSharedFinding]
    disagreements: list[FinalDisagreement]
    evidence_gaps: list[FinalEvidenceGap]
    overall_synthesis: str
