from __future__ import annotations

from typing import List

from pydantic import BaseModel


class ConflictModel(BaseModel):
    subject: str
    attribute: str
    sentence_1: str
    sentence_2: str
    conflict_type: str
    conflict_types: List[str]
    explanation: str
