from __future__ import annotations

from typing import Any, Dict, List, Tuple


def score_facts(facts: List[Dict[str, Any]], contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Score each statement deterministically from contradiction and reinforcement signals."""
    if not facts:
        return []

    scores = [1.0 for _ in facts]
    sentence_to_index: Dict[str, int] = {
        fact["sentence"].strip().lower(): idx for idx, fact in enumerate(facts)
    }

    for contradiction in contradictions:
        s1 = contradiction.get("sentence_1", "").strip().lower()
        s2 = contradiction.get("sentence_2", "").strip().lower()
        idx_1 = sentence_to_index.get(s1)
        idx_2 = sentence_to_index.get(s2)
        if idx_1 is not None:
            scores[idx_1] -= 0.4
        if idx_2 is not None:
            scores[idx_2] -= 0.4

    reinforcement_pairs = _find_reinforcements(facts)
    reinforced: set[int] = set()
    for idx_1, idx_2 in reinforcement_pairs:
        reinforced.add(idx_1)
        reinforced.add(idx_2)

    for idx in reinforced:
        scores[idx] += 0.2

    normalized = [_clamp(score, 0.0, 1.0) for score in scores]

    return [
        {
            "statement": fact["sentence"],
            "score": round(normalized[idx], 2),
        }
        for idx, fact in enumerate(facts)
    ]


def resolve_truth(statement_scores: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Resolve most likely truth statements based on deterministic confidence thresholds."""
    if not statement_scores:
        return {
            "status": "uncertain",
            "top_statements": [],
            "top_score": 0.0,
            "reason": "No statements available for resolution.",
        }

    ordered = sorted(statement_scores, key=lambda item: item["score"], reverse=True)
    top_score = ordered[0]["score"]

    if top_score < 0.5:
        return {
            "status": "uncertain",
            "top_statements": [],
            "top_score": top_score,
            "reason": "All statements are low confidence after conflict scoring.",
        }

    high_confidence = [item["statement"] for item in ordered if item["score"] > 0.7]
    if len(high_confidence) > 1:
        return {
            "status": "possible_truths",
            "top_statements": high_confidence,
            "top_score": top_score,
            "reason": "Multiple statements remain high confidence after contradiction analysis.",
        }

    return {
        "status": "most_likely_truth",
        "top_statements": [ordered[0]["statement"]],
        "top_score": top_score,
        "reason": "The top statement retains the highest confidence after penalties and reinforcement.",
    }


def generate_questions(
    facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
    timeline_variations: List[Dict[str, Any]] | None = None,
) -> List[str]:
    """Generate deterministic clarification questions from conflict patterns."""
    questions: List[str] = []
    conflict_types = {
        str(item.get("type") or "").strip().lower()
        for item in contradictions
        if str(item.get("type") or "").strip()
    }

    if any("financial_conflict" in c for c in conflict_types):
        questions.append("Which financial statement is audited?")
        questions.append("Are there official filings confirming profit or loss?")
        questions.append("Is there evidence of hidden debt?")

    if any("role_conflict" in c for c in conflict_types):
        questions.append("What was the official job title at the referenced time?")
        questions.append("Are there employment records supporting the stated role?")

    if any("location_conflict" in c for c in conflict_types):
        questions.append("Is there travel or GPS record confirming the location?")

    if any("time_conflict" in c for c in conflict_types) or _has_time_ambiguity(facts, contradictions, timeline_variations or []):
        questions.append("Can you provide timestamped evidence for the event sequence?")

    if any("legal_status" in str(fact.get("attribute", "")) for fact in facts):
        questions.append("Are there legal records or court documents validating legal status claims?")

    if not questions:
        questions.append("No critical clarification needed. Statements appear consistent after investigation checks.")

    deduped: List[str] = []
    for question in questions:
        if question not in deduped:
            deduped.append(question)
    return deduped


def _find_reinforcements(facts: List[Dict[str, Any]]) -> List[Tuple[int, int]]:
    pairs: List[Tuple[int, int]] = []
    seen: set[Tuple[int, int]] = set()

    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            f1 = facts[i]
            f2 = facts[j]

            if not f1.get("subject") or not f2.get("subject"):
                continue
            if f1["subject"] != f2["subject"]:
                continue
            if f1.get("polarity") != f2.get("polarity"):
                continue

            # Reinforcement is strict: same subject + polarity + location + time + date.
            if (
                f1.get("location") == f2.get("location")
                and f1.get("time") == f2.get("time")
                and f1.get("date") == f2.get("date")
            ):
                key = (i, j)
                if key not in seen:
                    seen.add(key)
                    pairs.append(key)

    return pairs


def _has_time_ambiguity(
    facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
    timeline_variations: List[Dict[str, Any]],
) -> bool:
    if not contradictions and not timeline_variations:
        return False

    sentences = {
        c.get("sentence_1", "").strip().lower() for c in contradictions
    } | {
        c.get("sentence_2", "").strip().lower() for c in contradictions
    } | {
        v.get("sentence_1", "").strip().lower() for v in timeline_variations
    } | {
        v.get("sentence_2", "").strip().lower() for v in timeline_variations
    }

    related = [
        fact
        for fact in facts
        if fact.get("sentence", "").strip().lower() in sentences
    ]

    if not related:
        return False

    contradiction_time_mismatch = len({fact.get("time") for fact in related}) > 1
    variation_detected = len(timeline_variations) > 0
    missing_time = any(fact.get("time") is None for fact in related)

    return missing_time or contradiction_time_mismatch or variation_detected


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))
