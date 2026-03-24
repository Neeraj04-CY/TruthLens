from __future__ import annotations

from typing import Any, Dict, List


def computeTrustVerdict(
    scores: List[Dict[str, Any]], contradictions: List[Dict[str, Any]]
) -> Dict[str, str]:
    highest_score = max((float(item.get("score", 0.0)) for item in scores), default=0.0)
    contradiction_count = len(contradictions)

    if highest_score >= 0.75 and contradiction_count < 2:
        verdict = "High Confidence"
    elif 0.5 <= highest_score < 0.75:
        verdict = "Medium Confidence"
    else:
        verdict = "Low Confidence"

    explanation = (
        f"Trust verdict is {verdict} because the highest statement score is {highest_score:.2f} "
        f"with {contradiction_count} contradiction(s) detected."
    )

    return {
        "level": verdict,
        "explanation": explanation,
    }
