
from pydantic import BaseModel


class CategoryDecision(BaseModel):
    """Validated decision for organizing a file."""

    category: str
    subcategory: str
    destination_folder: str
    requires_review: bool
    reason: str
