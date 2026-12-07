
from typing import Literal

from pydantic import BaseModel, Field


FileCategory = Literal[
    "Academic",
    "Finance",
    "Professional",
    "Projects",
    "Personal",
    "Other",
]


class FileAnalysis(BaseModel):
    """Structured AI analysis of a document."""

    summary: str

    category: FileCategory

    subcategory: str

    keywords: list[str] = Field(min_length=1)

    suggested_filename: str

    confidence: float = Field(ge=0.0, le=1.0)
