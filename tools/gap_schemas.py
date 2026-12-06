
from pydantic import BaseModel, Field


class GapSearchQuery(BaseModel):

    target_gap: str = Field(
        description="The evidence gap this search query is intended to address"
    )

    query: str = Field(
        description="A specific web search query designed to find evidence addressing the gap"
    )

    rationale: str = Field(
        description="Why this search query may help address the evidence gap"
    )


class GapSearchPlan(BaseModel):

    queries: list[GapSearchQuery] = Field(
        description="A small list of targeted follow-up research queries"
    )
