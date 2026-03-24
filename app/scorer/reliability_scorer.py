from __future__ import annotations

from typing import Any, Dict, List

from app.ontology.contradiction_rules import SEVERITY


CONFLICT_TYPE_PENALTIES = {
    "financial_conflict": 0.30,
    "role_conflict": 0.25,
    "employment_conflict": 0.25,
    "location_conflict": 0.25,
    "timeline_conflict": 0.15,
    "time_conflict": 0.20,
    "negation_conflict": 0.20,
    "semantic_conflict": 0.20,
    "logical_conflict": 0.15,
    "numeric_conflict": 0.15,
    "family_conflict": 0.20,
    "language_conflict": 0.20,
    "timeline_variation": 0.05,
}


def score_facts(
    facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
    timeline_variations: List[Dict[str, Any]] | None = None,
) -> List[Dict[str, Any]]:
    total_statements = max(1, len(facts))
    variation_count = len(timeline_variations or [])
    consistency_score = max(0.0, 1.0 - ((len(contradictions) + variation_count) / total_statements))

    scored: List[Dict[str, Any]] = []
    for fact in facts:
        sentence = str(fact.get("sentence", ""))
        attribute = str(fact.get("attribute", "unknown")).strip().lower()
        normalized_sentence = sentence.strip().lower()

        penalty = 0.0
        penalty_breakdown: List[str] = []
        conflict_count = 0
        for contradiction in contradictions:
            if sentence not in {str(contradiction.get("sentence_1", "")), str(contradiction.get("sentence_2", ""))}:
                continue
            conflict_count += 1
            for conflict_name, conflict_penalty in _penalties_for_conflict(contradiction, fallback_attribute=attribute):
                penalty += conflict_penalty
                penalty_breakdown.append(f"{conflict_name}:{conflict_penalty:.2f}")

        for variation in timeline_variations or []:
            if sentence not in {str(variation.get("sentence_1", "")), str(variation.get("sentence_2", ""))}:
                continue
            w = CONFLICT_TYPE_PENALTIES["timeline_variation"]
            penalty += w
            penalty_breakdown.append(f"timeline_variation:{w:.2f}")

        if conflict_count >= 2:
            penalty += 0.10
            penalty_breakdown.append("multi_conflict:0.10")

        source_support_score = 0.10 if _source_support_count(facts, normalized_sentence) >= 2 else 0.0
        score = max(0.0, (1.0 - penalty) * consistency_score)
        score = min(1.0, score + source_support_score)
        scored.append(
            {
                "sentence": sentence,
                "attribute": attribute,
                "normalized_value": fact.get("normalized_value"),
                "source_document": fact.get("source_document"),
                "source_support_score": round(source_support_score, 2),
                "contradiction_count": conflict_count,
                "score": round(score, 2),
                "penalties": round(penalty, 2),
                "penalty_breakdown": penalty_breakdown,
            }
        )

    return scored


def compute_reliability_score(
    total_statements: int,
    contradictions: List[Dict[str, Any]],
    timeline_variations: List[Dict[str, Any]] | None = None,
) -> float:
    if total_statements <= 0:
        return 0.0

    weighted_contradictions = sum(sum(value for _, value in _penalties_for_conflict(item)) for item in contradictions)
    weighted_contradictions += len(timeline_variations or []) * CONFLICT_TYPE_PENALTIES["timeline_variation"]
    score = 1.0 - (weighted_contradictions / total_statements)
    return round(max(0.0, min(1.0, score)), 2)


def compute_consistency_score(total_statements: int, contradiction_count: int) -> float:
    if total_statements <= 0:
        return 0.0
    return round(max(0.0, 1.0 - (contradiction_count / total_statements)), 2)


def _primary_conflict_type(contradiction: Dict[str, Any]) -> str:
    conflict_types = contradiction.get("conflict_types") or []
    if isinstance(conflict_types, list) and conflict_types:
        return str(conflict_types[0])
    return str(contradiction.get("conflict_type") or "semantic_conflict")


def _penalties_for_conflict(contradiction: Dict[str, Any], fallback_attribute: str = "unknown") -> List[tuple[str, float]]:
    conflict_types = contradiction.get("conflict_types") or []
    penalties: List[tuple[str, float]] = []

    if isinstance(conflict_types, list):
        for conflict_type in conflict_types:
            conflict_name = str(conflict_type).strip().lower()
            if conflict_name in CONFLICT_TYPE_PENALTIES:
                penalties.append((conflict_name, CONFLICT_TYPE_PENALTIES[conflict_name]))

    primary = str(contradiction.get("conflict_type") or "").strip().lower()
    if primary in CONFLICT_TYPE_PENALTIES:
        penalties.append((primary, CONFLICT_TYPE_PENALTIES[primary]))

    if penalties:
        deduped: List[tuple[str, float]] = []
        seen = set()
        for item in penalties:
            if item[0] in seen:
                continue
            seen.add(item[0])
            deduped.append(item)
        return deduped

    c_attr = str(contradiction.get("attribute", fallback_attribute)).strip().lower()
    return [(c_attr, SEVERITY.get(c_attr, SEVERITY["unknown"]))]


def _source_support_count(facts: List[Dict[str, Any]], normalized_sentence: str) -> int:
    documents = {
        str(fact.get("source_document") or "").strip()
        for fact in facts
        if str(fact.get("sentence", "")).strip().lower() == normalized_sentence and str(fact.get("source_document") or "").strip()
    }
    return len(documents)
