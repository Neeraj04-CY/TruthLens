from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter

from app.api import routes as legacy_routes


router = APIRouter()


@router.get("/demo-scenarios")
def get_demo_scenarios() -> Dict[str, str]:
    return legacy_routes.get_demo_scenarios()


@router.post("/analyze")
def analyze(payload: Dict[str, Any]) -> Dict[str, Any]:
    return legacy_routes.analyze(payload)
