from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, File, UploadFile

from app.api import routes as legacy_routes


router = APIRouter()


@router.post("/analyze-files")
async def analyze_files(files: List[UploadFile] = File(...)) -> Dict[str, Any]:
    return await legacy_routes.analyze_files(files)
