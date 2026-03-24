from __future__ import annotations

from typing import Any, Dict, List, Optional


def select_top_fact(
    scored_facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]] | None = None,
    timeline_variations: List[Dict[str, Any]] | None = None,
) -> Optional[Dict[str, Any]]:
    if not scored_facts:
        return None

    contradiction_counts = _sentence_conflict_counts(contradictions or [])
    timeline_inconsistency = _sentence_timeline_inconsistency_counts(timeline_variations or [])

    ordered = sorted(
        scored_facts,
        key=lambda item: (
            float(item.get("score", 0.0)),
            float(item.get("source_support_score", 0.0)),
            -int(contradiction_counts.get(str(item.get("sentence", "")).strip().lower(), item.get("contradiction_count", 0))),
            -int(timeline_inconsistency.get(str(item.get("sentence", "")).strip().lower(), 0)),
        ),
        reverse=True,
    )
    return ordered[0]


def compute_verdict(reliability_score: float, contradiction_count: int) -> str:
    if contradiction_count == 0 and reliability_score >= 0.8:
        return "High Confidence"
    if reliability_score >= 0.45 and contradiction_count <= 2:
        return "Moderate Confidence"
    return "Low Confidence"


def generate_decision_trace(top_fact: Optional[Dict[str, Any]], contradictions: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not top_fact:
        return {
            "selected_statement": "Uncertain",
            "score": 0.0,
            "reason": "No statement could be selected because no valid facts were extracted.",
            "penalty_summary": ["No contradiction penalties were applied because no comparable statements were found."],
        }

    explanations = [str(item.get("explanation", "")).strip() for item in contradictions if str(item.get("explanation", "")).strip()]
    return {
        "selected_statement": top_fact["sentence"],
        "score": top_fact["score"],
        "reason": "Selected as the highest-confidence statement with least conflict load and strongest support signals.",
        "penalty_summary": [f"{len(contradictions)} contradictions impacted confidence"] + explanations[:3],
    }


def _sentence_conflict_counts(contradictions: List[Dict[str, Any]]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for item in contradictions:
        for key in ["sentence_1", "sentence_2"]:
            sentence = str(item.get(key, "")).strip().lower()
            if not sentence:
                continue
            counts[sentence] = counts.get(sentence, 0) + 1
    return counts


def _sentence_timeline_inconsistency_counts(timeline_variations: List[Dict[str, Any]]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for item in timeline_variations:
        for key in ["sentence_1", "sentence_2"]:
            sentence = str(item.get(key, "")).strip().lower()
            if not sentence:
                continue
            counts[sentence] = counts.get(sentence, 0) + 1
    return counts
