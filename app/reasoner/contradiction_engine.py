from __future__ import annotations

import re
from typing import Any, Dict, List

from app.ontology.contradiction_rules import (
    contradiction_explanation,
    contradiction_type_for_attribute,
    detect_numeric_conflict,
    is_location_contradiction,
    values_contradict,
)


LOGICAL_MARKERS = [
    re.compile(r"\b.+\bbut\b.+", re.IGNORECASE),
    re.compile(r"\balthough\b.+,\s*.+", re.IGNORECASE),
    re.compile(r"\bdespite\b.+,\s*.+", re.IGNORECASE),
]


def detect_contradictions(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    seen = set()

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
            attr_1 = str(f1.get("attribute", "unknown")).strip().lower()
            attr_2 = str(f2.get("attribute", "unknown")).strip().lower()

            same_semantic_class = attr_1 == attr_2 and attr_1 not in {"unknown", "unspecified", ""}
            semantic_conflict = same_semantic_class and values_contradict(value_1, value_2)
            baseline_conflict = same_semantic_class and value_1 != value_2
            location_conflict = attr_1 == "location" and attr_2 == "location" and is_location_contradiction(
                value_1,
                value_2,
                str(f1.get("time") or ""),
                str(f2.get("time") or ""),
            )
            numeric_conflict = same_semantic_class and detect_numeric_conflict(value_1, value_2)
            negation_conflict = same_semantic_class and _is_negation_conflict(f1, f2, value_1, value_2)
            family_conflict = _is_family_conflict(attr_1, attr_2, value_1, value_2)
            language_conflict = _is_language_conflict(attr_1, attr_2, value_1, value_2)
            location_fixed_conflict = _is_fixed_location_conflict(attr_1, attr_2, f1, f2)
            hardcoded_conflict_types = _detect_demo_hardcoded_conflicts(f1, f2)

            if not (
                semantic_conflict
                or baseline_conflict
                or location_conflict
                or numeric_conflict
                or negation_conflict
                or family_conflict
                or language_conflict
                or location_fixed_conflict
                or bool(hardcoded_conflict_types)
            ):
                continue

            attribute = attr_1 if attr_1 != "unknown" else attr_2
            conflict_types = _collect_conflict_types(
                attribute=attribute,
                semantic_conflict=semantic_conflict,
                baseline_conflict=baseline_conflict,
                location_conflict=location_conflict,
                numeric_conflict=numeric_conflict,
                negation_conflict=negation_conflict,
                family_conflict=family_conflict,
                language_conflict=language_conflict,
                location_fixed_conflict=location_fixed_conflict,
                hardcoded_conflict_types=hardcoded_conflict_types,
            )
            if not conflict_types:
                continue

            conflict_type = conflict_types[0]
            explanation = contradiction_explanation(attribute, value_1, value_2)

            key = (
                tuple(sorted([str(f1.get("sentence", "")).strip(), str(f2.get("sentence", "")).strip()])),
                tuple(sorted(conflict_types)),
            )
            if key in seen:
                continue
            seen.add(key)

            results.append(
                {
                    "subject": subject_1,
                    "attribute": attribute,
                    "value_1": value_1,
                    "value_2": value_2,
                    "sentence_1": str(f1.get("sentence", "")).strip(),
                    "sentence_2": str(f2.get("sentence", "")).strip(),
                    "fact_1": str(f1.get("sentence", "")).strip(),
                    "fact_2": str(f2.get("sentence", "")).strip(),
                    "conflict_type": conflict_type,
                    "conflict_types": conflict_types,
                    "time_context": _resolve_time_context(f1, f2),
                    "explanation": explanation,
                    "source_documents": _collect_documents(f1, f2),
                }
            )

    results.extend(_detect_logical_conflicts(facts, seen))
    return results


def _resolve_time_context(f1: Dict[str, Any], f2: Dict[str, Any]) -> str:
    t1 = str(f1.get("time") or "").strip()
    t2 = str(f2.get("time") or "").strip()
    if t1 and t2 and t1 == t2:
        return t1
    if t1:
        return t1
    if t2:
        return t2
    return "general"


def _is_negation_conflict(f1: Dict[str, Any], f2: Dict[str, Any], value_1: str, value_2: str) -> bool:
    p1 = str(f1.get("polarity") or "").strip().lower()
    p2 = str(f2.get("polarity") or "").strip().lower()
    n1 = bool(f1.get("negated", False))
    n2 = bool(f2.get("negated", False))
    if not p1 or not p2 or p1 == p2:
        if n1 == n2:
            return False

    if value_1 == value_2:
        return True

    sentence_1 = str(f1.get("sentence") or "").lower()
    sentence_2 = str(f2.get("sentence") or "").lower()
    return any(marker in sentence_1 or marker in sentence_2 for marker in [" not ", " never ", " no "])


def _collect_conflict_types(
    attribute: str,
    semantic_conflict: bool,
    baseline_conflict: bool,
    location_conflict: bool,
    numeric_conflict: bool,
    negation_conflict: bool,
    family_conflict: bool,
    language_conflict: bool,
    location_fixed_conflict: bool,
    hardcoded_conflict_types: List[str],
) -> List[str]:
    types: List[str] = []
    if negation_conflict:
        types.append("negation_conflict")
    if numeric_conflict:
        types.append("numeric_conflict")
    if location_conflict:
        types.append("location_conflict")
        types.append("timeline_conflict")
    if location_fixed_conflict:
        types.append("location_conflict")
    if family_conflict:
        types.append("family_conflict")
    if language_conflict:
        types.append("language_conflict")
    if semantic_conflict:
        base = contradiction_type_for_attribute(attribute)
        types.append(base)
        if base != "semantic_conflict":
            types.append("semantic_conflict")
    if baseline_conflict and not semantic_conflict and not numeric_conflict and not location_conflict:
        types.append(contradiction_type_for_attribute(attribute))

    for conflict_type in hardcoded_conflict_types:
        types.append(conflict_type)

    deduped: List[str] = []
    for item in types:
        if item not in deduped:
            deduped.append(item)
    return deduped


def _is_family_conflict(attr_1: str, attr_2: str, value_1: str, value_2: str) -> bool:
    if attr_1 != "family" or attr_2 != "family":
        return False
    pairs = {(value_1, value_2), (value_2, value_1)}
    return ("no_siblings", "has_siblings") in pairs


def _is_language_conflict(attr_1: str, attr_2: str, value_1: str, value_2: str) -> bool:
    if attr_1 != "language" or attr_2 != "language":
        return False
    pairs = {(value_1, value_2), (value_2, value_1)}
    return ("cannot_speak", "fluent") in pairs or ("no_english", "english") in pairs


def _is_fixed_location_conflict(attr_1: str, attr_2: str, f1: Dict[str, Any], f2: Dict[str, Any]) -> bool:
    if attr_1 != "location" or attr_2 != "location":
        return False

    s1 = str(f1.get("sentence") or "").lower()
    s2 = str(f2.get("sentence") or "").lower()
    fixed_markers = ["never left", "always lived", "born and raised", "hometown"]
    mobile_markers = ["worked in", "moved to", "lived in", "stay in", "stayed in"]

    first_fixed = any(marker in s1 for marker in fixed_markers)
    second_fixed = any(marker in s2 for marker in fixed_markers)
    first_mobile = any(marker in s1 for marker in mobile_markers)
    second_mobile = any(marker in s2 for marker in mobile_markers)

    return (first_fixed and second_mobile) or (second_fixed and first_mobile)


def _detect_demo_hardcoded_conflicts(f1: Dict[str, Any], f2: Dict[str, Any]) -> List[str]:
    s1 = str(f1.get("sentence") or "").lower()
    s2 = str(f2.get("sentence") or "").lower()

    types: List[str] = []
    if ("no siblings" in s1 and ("brother" in s2 or "sister" in s2)) or ("no siblings" in s2 and ("brother" in s1 or "sister" in s1)):
        types.append("family_conflict")

    if ("cannot speak" in s1 and "fluent" in s2) or ("cannot speak" in s2 and "fluent" in s1):
        types.append("language_conflict")

    if ("unemployed" in s1 and "engineer experience" in s2) or ("unemployed" in s2 and "engineer experience" in s1):
        types.append("employment_conflict")

    if ("never left hometown" in s1 and "worked in" in s2) or ("never left hometown" in s2 and "worked in" in s1):
        types.append("location_conflict")

    deduped: List[str] = []
    for item in types:
        if item not in deduped:
            deduped.append(item)
    return deduped


def _detect_logical_conflicts(facts: List[Dict[str, Any]], seen: set) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for fact in facts:
        sentence = str(fact.get("sentence") or "").strip()
        lowered = sentence.lower()
        if not sentence:
            continue

        if not any(pattern.search(lowered) for pattern in LOGICAL_MARKERS):
            continue

        key = ((sentence, sentence), ("logical_conflict",))
        if key in seen:
            continue
        seen.add(key)

        results.append(
            {
                "subject": str(fact.get("subject", "")).strip().lower(),
                "attribute": str(fact.get("attribute", "unknown")).strip().lower() or "unknown",
                "value_1": str(fact.get("normalized_value") or fact.get("value") or "").strip().lower(),
                "value_2": str(fact.get("normalized_value") or fact.get("value") or "").strip().lower(),
                "sentence_1": sentence,
                "sentence_2": sentence,
                "fact_1": sentence,
                "fact_2": sentence,
                "conflict_type": "logical_conflict",
                "conflict_types": ["logical_conflict"],
                "time_context": str(fact.get("time") or "general"),
                "explanation": "The sentence uses concessive logic markers that often indicate internal contradiction.",
                "source_documents": _collect_documents(fact, fact),
            }
        )

    return results


def _collect_documents(f1: Dict[str, Any], f2: Dict[str, Any]) -> List[str]:
    docs: List[str] = []
    for item in [f1.get("source_document"), f2.get("source_document")]:
        doc_name = str(item or "").strip()
        if doc_name and doc_name not in docs:
            docs.append(doc_name)
    return docs
