from __future__ import annotations

from typing import Any, Dict, List
from app.core.contradiction_rules import SEVERITY


_PENALTY_MAP = {
    **SEVERITY,
    "age": 0.25,
    "family": 0.20,
    "tech_usage": 0.20,
    "unknown": 0.20,
}

_ATTRIBUTE_LABEL_MAP = {
    "Diet Conflict": "diet",
    "Career Conflict": "career",
    "Location Conflict": "location",
    "Language Conflict": "language",
    "Family Conflict": "family",
    "Education Conflict": "education",
    "Age Conflict": "age",
    "Asset Conflict": "asset",
    "Tech Usage Conflict": "tech_usage",
    "Wake Time Conflict": "wake_time",
    "Financial Conflict": "financial_state",
}


def score_facts(facts: List[Dict[str, Any]], contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    scored: List[Dict[str, Any]] = []
    total_statements = max(1, len(facts))
    consistency_score = max(0.0, 1.0 - (len(contradictions) / total_statements))

    for fact in facts:
        sentence = fact.get("sentence", "")
        attribute = str(fact.get("attribute", "unknown")).strip().lower()
        total_penalty = 0.0
        penalty_breakdown: List[str] = []

        for contradiction in contradictions:
            if sentence not in (
                contradiction.get("sentence_1"),
                contradiction.get("sentence_2"),
                contradiction.get("fact_1"),
                contradiction.get("fact_2"),
            ):
                continue

            contradiction_attribute = str(contradiction.get("attribute", attribute)).strip().lower() or "unknown"
            attribute_penalty = _PENALTY_MAP.get(contradiction_attribute, _PENALTY_MAP.get(attribute, 0.20))
            total_penalty += attribute_penalty
            penalty_breakdown.append(f"{contradiction_attribute}:{attribute_penalty:.2f}")

            conflict_types = contradiction.get("conflict_types", [])
            for conflict_type in conflict_types:
                label = _ATTRIBUTE_LABEL_MAP.get(conflict_type)
                if label in {"financial_state", "career", "education", "asset", "diet", "language", "wake_time", "location"}:
                    total_penalty += _PENALTY_MAP[label]
                    penalty_breakdown.append(f"{label}:{_PENALTY_MAP[label]:.2f}")

        score = max(0.0, (1.0 - total_penalty) * consistency_score)
        scored.append(
            {
                "sentence": sentence,
                "attribute": attribute,
                "normalized_value": fact.get("normalized_value"),
                "score": round(score, 2),
                "penalties": round(total_penalty, 2),
                "penalty_breakdown": penalty_breakdown,
            }
        )

    return scored
