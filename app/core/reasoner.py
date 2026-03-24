from typing import Any, Dict, List, Optional
from app.core.fact import Fact
from app.core.contradiction_rules import (
    are_contradictory,
    contradiction_explanation,
    contradiction_label,
    infer_attribute,
    semantic_attribute_from_values,
)
from app.memory.memory_base import MemoryBase
from app.utils.time_utils import resolve_time_window, time_windows_overlap
from app.utils.location_utils import locations_equivalent


class ContradictionType:
    NEGATION_CONFLICT = "negation_conflict"
    SPATIAL_CONFLICT = "spatial_conflict"


def events_equivalent(a: Fact, b: Fact) -> bool:
    return a.subject == b.subject and a.predicate == b.predicate


def time_overlaps(a: Fact, b: Fact) -> bool:
    a_start, a_end = resolve_time_window(a.time, a.time_window)
    b_start, b_end = resolve_time_window(b.time, b.time_window)
    return time_windows_overlap(a_start, a_end, b_start, b_end)


def negation_conflict(a: Fact, b: Fact) -> bool:
    if a.polarity == b.polarity:
        return False
    return a.object == b.object


def spatial_conflict(a: Fact, b: Fact) -> bool:
    if a.predicate != "location_at_time" or b.predicate != "location_at_time":
        return False
    if a.polarity != "asserted" or b.polarity != "asserted":
        return False
    return not locations_equivalent(a.object, b.object)


def contradiction_type(a: Fact, b: Fact) -> Optional[str]:
    if not events_equivalent(a, b):
        return None
    if not time_overlaps(a, b):
        return None
    if negation_conflict(a, b):
        return ContradictionType.NEGATION_CONFLICT
    if spatial_conflict(a, b):
        return ContradictionType.SPATIAL_CONFLICT
    return None


class Reasoner:
    """
    Rule-based contradiction engine.
    Current rule: same subject + predicate + time but conflicting object (location).
    """

    def __init__(self, memory: MemoryBase):
        self.memory = memory

    def check_and_store(self, fact: Fact) -> List[Fact]:
        contradictions: List[Fact] = []

        existing = self.memory.query(fact.key())
        for other in existing:
            if self._contradicts(fact, other):
                contradictions.append(other)

        self.memory.store(fact)
        return contradictions

    def _contradicts(self, a: Fact, b: Fact) -> bool:
        return contradiction_type(a, b) is not None

    def contradiction_type(self, a: Fact, b: Fact) -> Optional[str]:
        return contradiction_type(a, b)


def deduplicate_conflicts(conflicts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    unique: List[Dict[str, Any]] = []

    for conflict in conflicts:
        sentence_a = str(conflict.get("fact_1", conflict.get("sentence_1", "")))
        sentence_b = str(conflict.get("fact_2", conflict.get("sentence_2", "")))
        key = tuple(sorted([sentence_a, sentence_b]))
        if key not in seen:
            seen.add(key)
            unique.append(conflict)

    return unique


def detect_contradictions(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Semantic contradiction detector using normalization and ontology rules."""
    if len(facts) < 2:
        return []

    contradictions: List[Dict[str, Any]] = []

    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            f1 = facts[i]
            f2 = facts[j]
            subject_1 = str(f1.get("subject", "")).strip().lower()
            subject_2 = str(f2.get("subject", "")).strip().lower()

            if not subject_1 or subject_1 != subject_2:
                continue

            value_1 = str(f1.get("normalized_value") or f1.get("value") or "").strip().lower()
            value_2 = str(f2.get("normalized_value") or f2.get("value") or "").strip().lower()

            attribute_1 = infer_attribute(str(f1.get("attribute", "")), value_1)
            attribute_2 = infer_attribute(str(f2.get("attribute", "")), value_2)
            semantic_attribute = semantic_attribute_from_values(value_1, value_2, fallback=attribute_1 or attribute_2)

            if not are_contradictory(value_1, value_2, attribute_1, attribute_2):
                if semantic_attribute == "age" and not _age_conflict(value_1, value_2):
                    continue
                if semantic_attribute != "age":
                    continue

            conflict_label = contradiction_label(semantic_attribute)
            explanation = contradiction_explanation(semantic_attribute, value_1, value_2)

            conflict_types = [conflict_label]
            if _negation_conflict(f1, f2):
                conflict_types.append("Negation Conflict")

            contradictions.append(
                {
                    "subject": subject_1,
                    "attribute": semantic_attribute,
                    "value_1": value_1,
                    "value_2": value_2,
                    "sentence_1": str(f1.get("sentence", "")).strip(),
                    "sentence_2": str(f2.get("sentence", "")).strip(),
                    "fact_1": str(f1.get("sentence", "")).strip(),
                    "fact_2": str(f2.get("sentence", "")).strip(),
                    "conflict_type": conflict_label,
                    "conflict_types": conflict_types,
                    "time_context": _resolve_time_context(f1, f2),
                    "explanation": explanation,
                }
            )

    return deduplicate_conflicts(contradictions)


def _age_conflict(value_1: str, value_2: str) -> bool:
    if value_1.isdigit() and value_2.isdigit():
        return value_1 != value_2

    age_num = None
    birth_year = None
    for value in [value_1, value_2]:
        if value.isdigit():
            age_num = int(value)
        if value.endswith("_birth") and value[:-6].isdigit():
            birth_year = int(value[:-6])

    if age_num is None or birth_year is None:
        return value_1 != value_2

    expected_age = 2026 - birth_year
    return abs(expected_age - age_num) > 1


def _negation_conflict(f1: Dict[str, Any], f2: Dict[str, Any]) -> bool:
    p1 = f1.get("polarity")
    p2 = f2.get("polarity")
    if not p1 or not p2 or p1 == p2:
        return False
    return str(f1.get("normalized_value") or f1.get("value") or "") == str(f2.get("normalized_value") or f2.get("value") or "")


def _location_conflict(f1: Dict[str, Any], f2: Dict[str, Any]) -> bool:
    return bool(
        f1.get("time")
        and f2.get("time")
        and f1.get("time") == f2.get("time")
        and f1.get("location")
        and f2.get("location")
        and f1.get("location") != f2.get("location")
    )


def _time_conflict(f1: Dict[str, Any], f2: Dict[str, Any]) -> bool:
    return bool(
        f1.get("location")
        and f2.get("location")
        and f1.get("location") == f2.get("location")
        and f1.get("time")
        and f2.get("time")
        and f1.get("time") != f2.get("time")
    )


def _resolve_time_context(f1: Dict[str, Any], f2: Dict[str, Any]) -> str:
    t1 = str(f1.get("time") or "").strip()
    t2 = str(f2.get("time") or "").strip()
    if t1 and t1 == t2:
        return t1
    if t1:
        return t1
    if t2:
        return t2
    return "general"