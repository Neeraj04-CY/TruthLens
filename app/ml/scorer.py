from app.core.fact import Fact
from app.ml.features import extract_features
from typing import Any, Dict, List


def score_fact(fact: Fact) -> float:
    """
    Simple heuristic score. Replace with model later.
    """
    feats = extract_features(fact)
    score = 0.5 * feats["confidence"] + 0.25 * feats["has_time"] + 0.25 * feats["has_location"]
    return min(1.0, score)


def score_facts(facts: List[Dict[str, Any]], contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Weighted deterministic scoring based on contradiction penalties."""
    scores: List[Dict[str, Any]] = []

    for fact in facts:
        score = 1.0

        for contradiction in contradictions:
            if fact.get("sentence") in (contradiction.get("sentence_1"), contradiction.get("sentence_2")):
                if contradiction.get("type") == "Negation Conflict":
                    score -= 0.4
                elif contradiction.get("type") == "Location Conflict":
                    score -= 0.3
                else:
                    score -= 0.2

        score = max(score, 0.0)
        scores.append({**fact, "score": round(score, 2)})

    return scores