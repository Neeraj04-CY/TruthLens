from __future__ import annotations

from typing import Any, Dict, List, Optional


def select_top_fact(scored_facts: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not scored_facts:
        return None

    ordered = sorted(scored_facts, key=lambda item: item.get("score", 0.0), reverse=True)
    return ordered[0]


def compute_verdict(
    scored_facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
    consistency_score: Optional[float] = None,
) -> str:
    contradiction_count = len(contradictions)
    if contradiction_count == 0:
        return "High Confidence"

    if consistency_score is not None and consistency_score < 0.45:
        return "Low Confidence"

    if contradiction_count <= 2:
        return "Moderate Confidence"

    return "Low Confidence"


def generate_summary(verdict: str, contradictions: List[Dict[str, Any]]) -> str:
    if not contradictions:
        return "No conflicting information detected. All statements are consistent."

    attributes = [str(item.get("attribute", "")).strip().lower() for item in contradictions]
    labels = _human_attribute_labels(attributes)
    attribute_text = ", ".join(labels[:3]) if labels else "multiple"

    if verdict == "Low Confidence":
        return (
            f"Multiple conflicting statements were detected across {attribute_text} information. "
            "Therefore overall trust in the information is low."
        )

    if verdict == "Moderate Confidence":
        return (
            f"Conflicting statements were detected across {attribute_text} information. "
            "Therefore overall trust in the information is moderate."
        )

    return "Information appears consistent with minimal conflicts."


def generate_decision_trace(
    top_fact: Optional[Dict[str, Any]],
    scored_facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
) -> Dict[str, Any]:
    if not top_fact:
        return {
            "selected_statement": "Uncertain",
            "score": 0.0,
            "reason": "No statement could be selected because no valid facts were extracted.",
            "penalty_summary": [
                "No contradiction penalties were applied because no comparable statements were found."
            ],
        }

    explanation_lines = [
        str(item.get("explanation", "")).strip()
        for item in contradictions
        if str(item.get("explanation", "")).strip()
    ]

    return {
        "selected_statement": top_fact["sentence"],
        "score": top_fact["score"],
        "reason": "Selected as highest scoring statement after deterministic attribute-based contradiction penalties.",
        "penalty_summary": [f"{len(contradictions)} contradictions reduced competing statements' scores"] + explanation_lines[:3],
    }


def generate_presentation_summary(
    verdict: str,
    contradictions: List[Dict[str, Any]],
    grouped_conflicts: List[Dict[str, Any]],
    top_fact: str,
) -> str:
    if verdict == "High Confidence":
        return "No contradictions were detected. All statements are consistent, so the information is considered reliable."

    if verdict == "Moderate Confidence":
        return (
            "Some conflicting information was detected, but a few statements remained consistent. "
            "The system selected the most reliable statement based on contradiction penalties."
        )

    attributes = _extract_group_attributes(grouped_conflicts, contradictions)
    attribute_text = ", ".join(attributes[:3]) if attributes else "multiple categories"
    return (
        f"The system detected multiple contradictions across {attribute_text} information. "
        "Because several statements conflict with each other, overall trust in the information is low. "
        f"The most consistent statement is: '{top_fact}'."
    )


def _human_attribute_labels(attributes: List[str]) -> List[str]:
    mapping = {
        "job": "career",
        "tech_usage": "technology usage",
        "wake_time": "wake time",
    }
    ordered: List[str] = []
    for attribute in attributes:
        if not attribute:
            continue
        label = mapping.get(attribute, attribute)
        if label not in ordered:
            ordered.append(label)
    return ordered


def _extract_group_attributes(
    grouped_conflicts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
) -> List[str]:
    grouped = [
        str(item.get("attribute", "")).strip().lower()
        for item in grouped_conflicts
        if str(item.get("attribute", "")).strip()
    ]
    if grouped:
        return _human_attribute_labels(grouped)

    from_contradictions = [str(item.get("attribute", "")).strip().lower() for item in contradictions]
    return _human_attribute_labels(from_contradictions)
