"""Data models for snippets."""

from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


@dataclass
class Snippet:
    """Represents a code snippet."""

    id: Optional[int]
    title: str
    description: str
    code: str
    language: str
    tags: List[str]
    created_at: str
    updated_at: str

    @classmethod
    def from_db_row(cls, row: tuple, tags: List[str]) -> "Snippet":
        """Create a Snippet from a database row."""
        return cls(
            id=row[0],
            title=row[1],
            description=row[2],
            code=row[3],
            language=row[4],
            created_at=row[5],
            updated_at=row[6],
            tags=tags
        )
