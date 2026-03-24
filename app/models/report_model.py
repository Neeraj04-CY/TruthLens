from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel


class ReportModel(BaseModel):
    verdict: str
    reliability_score: float
    top_fact: str
    truth_report: str
    metrics: Dict[str, Any]
    grouped_conflicts: List[Dict[str, Any]]
