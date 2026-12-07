
from pydantic import BaseModel, Field


class FileReadResult(BaseModel):
    """
    Structured representation of an extracted file.
    """

    file_name: str
    file_path: str
    extension: str
    file_size_bytes: int = Field(ge=0)
    content: str
    content_hash: str
