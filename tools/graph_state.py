
from typing import TypedDict

from tools.schemas import SourceNote
from tools.comparison_schemas import FinalComparisonReport
from tools.gap_schemas import GapSearchQuery


class ResearchState(TypedDict, total=False):

    research_topic: str

    sources: list[dict]

    research_notes: list[SourceNote]

    comparison_report: FinalComparisonReport

    followup_queries: list[GapSearchQuery]

    iteration: int

    max_iterations: int

    report_path: str
