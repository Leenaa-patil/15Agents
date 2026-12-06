
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class ResearchClaim(BaseModel):
    claim: str = Field(
        description="An important claim made by the article"
    )

    supporting_evidence: str = Field(
        description="Specific evidence provided by the article, or state that none is provided"
    )


class SourceNote(BaseModel):
    title: str
    url: str

    summary: str = Field(
        description="A concise and accurate article summary"
    )

    key_claims: list[ResearchClaim]

    author_limitations: list[str] = Field(
        description="Limitations explicitly acknowledged by the author"
    )

    analyst_observations: list[str] = Field(
        description="Weaknesses independently noticed by the analyst"
    )

    evidence_quality: Literal[
        "strong",
        "moderate",
        "weak",
        "unsupported"
    ]

    research_relevance: str = Field(
        description="How the article relates to the research topic"
    )

    study_context: str = Field(
        default="Not clearly specified",
        description=(
            "Research task, dataset or population, data modality, "
            "model, baseline, metrics and validation method. "
            "Use Not reported for unavailable information."
        )
    )

    @field_validator("evidence_quality", mode="before")
    @classmethod
    def normalize_evidence_quality(cls, value):
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("study_context", mode="before")
    @classmethod
    def normalize_study_context(cls, value):
        if isinstance(value, dict):
            return "; ".join(
                f"{key}: {item}" for key, item in value.items()
            )
        return str(value) if value is not None else "Not clearly specified"
