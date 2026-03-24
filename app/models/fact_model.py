from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class FactModel(BaseModel):
    subject: str
    attribute: str
    value: str
    normalized_value: Optional[str] = None
    sentence: str
    source_document: Optional[str] = None
    negated: bool = False
    time: Optional[str] = None
