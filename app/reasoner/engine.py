from typing import Any, Dict, List, Tuple


def detect_contradictions(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if len(facts) < 2:
        return []

    results: List[Dict[str, Any]] = []
    seen: set[Tuple[str, str, str]] = set()

    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            f1, f2 = facts[i], facts[j]

            if not f1["subject"] or not f2["subject"]:
                continue

            if f1["subject"] != f2["subject"]:
                continue

            # Timeline-aware rule: contradictions are only valid when timestamps match.
            if not _time_matches(f1, f2):
                continue

            conflict_type = ""

            if (
                f1["polarity"] != f2["polarity"]
                and (f1["location"] == f2["location"] or (f1["time"] and f1["time"] == f2["time"]))
            ):
                conflict_type = "Negation Conflict"
            elif (
                f1["time"]
                and f2["time"]
                and f1["time"] == f2["time"]
                and f1["location"]
                and f2["location"]
                and f1["location"] != f2["location"]
            ):
                conflict_type = "Location Conflict"

            if not conflict_type:
                continue

            key = _dedupe_key(conflict_type, f1["sentence"], f2["sentence"])
            if key in seen:
                continue
            seen.add(key)
            results.append(build_result(conflict_type, f1, f2))

    return results


def detect_timeline_variations(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return mismatched-time fact pairs that look conflicting but are timeline variations."""
    if len(facts) < 2:
        return []

    variations: List[Dict[str, Any]] = []
    seen: set[Tuple[str, str]] = set()

    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            f1, f2 = facts[i], facts[j]
            if not f1.get("subject") or not f2.get("subject"):
                continue
            if f1["subject"] != f2["subject"]:
                continue
            if _time_matches(f1, f2):
                continue

            appears_conflicting = (
                (f1.get("polarity") != f2.get("polarity") and f1.get("location") == f2.get("location"))
                or (
                    f1.get("location")
                    and f2.get("location")
                    and f1.get("location") != f2.get("location")
                )
            )
            if not appears_conflicting:
                continue

            key = tuple(sorted([f1["sentence"].strip().lower(), f2["sentence"].strip().lower()]))
            if key in seen:
                continue
            seen.add(key)
            variations.append(
                {
                    "type": "Timeline Variation",
                    "sentence_1": f1["sentence"],
                    "sentence_2": f2["sentence"],
                    "time_1": f1.get("time"),
                    "time_2": f2.get("time"),
                    "explanation": "Statements differ by timestamp and are treated as timeline variation, not contradiction.",
                }
            )

    return variations


def build_result(conflict_type: str, f1: Dict[str, Any], f2: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "type": conflict_type,
        "subject": f1.get("subject", ""),
        "time": f1.get("time") if f1.get("time") == f2.get("time") else None,
        "sentence_1": f1["sentence"],
        "sentence_2": f2["sentence"],
        "confidence": 0.9,
        "explanation": generate_explanation(conflict_type),
    }


def generate_explanation(conflict_type: str) -> str:
    explanations = {
        "Negation Conflict": "The subject is both affirmed and denied in the same context.",
        "Location Conflict": "The subject is assigned two different locations at the same time.",
    }
    return explanations.get(conflict_type, "Logical inconsistency detected.")


def _dedupe_key(conflict_type: str, sentence_1: str, sentence_2: str) -> Tuple[str, str, str]:
    ordered = tuple(sorted([sentence_1.strip().lower(), sentence_2.strip().lower()]))
    return conflict_type, ordered[0], ordered[1]


def _time_matches(f1: Dict[str, Any], f2: Dict[str, Any]) -> bool:
    t1 = f1.get("time")
    t2 = f2.get("time")
    return bool(t1 and t2 and t1 == t2)
