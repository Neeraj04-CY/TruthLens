from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter

from app.api import routes as legacy_routes


router = APIRouter()


@router.post("/report/preview")
def report_preview(payload: Dict[str, Any]) -> Dict[str, Any]:
    text = str(payload.get("text", "")).strip()
    result = legacy_routes.run_full_pipeline(text) if text else {"error": True, "message": "text is required"}
    if result.get("error"):
        return result
    return {
        "verdict": result.get("verdict"),
        "reliability_score": result.get("reliability_score"),
        "top_fact": result.get("top_fact"),
        "truth_report": result.get("truth_report"),
    }
