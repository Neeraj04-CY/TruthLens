from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
ACTION_RE = re.compile(r"\b([a-zA-Z]+ed|[a-zA-Z]+ing|is|are|was|were|worked|works|reported|promised|left|owns|hired|fired)\b")


def extract_time_reference(sentence: str, fallback: Optional[str] = None) -> str:
    text = sentence.lower()

    date_match = DATE_RE.search(text)
    if date_match:
        return date_match.group(0)

    year_match = YEAR_RE.search(text)
    if year_match:
        return year_match.group(1)

    for marker in ["currently", "previously", "later", "before", "after"]:
        if marker in text:
            return marker

    return fallback or "unspecified"


def build_timeline(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    events: List[Dict[str, Any]] = []
    for fact in facts:
        sentence = str(fact.get("sentence", ""))
        time_ref = extract_time_reference(sentence, fallback=str(fact.get("time") or ""))
        subject = str(fact.get("subject", "")).strip().lower()
        attribute = str(fact.get("attribute", "")).strip().lower()
        action = _extract_action(sentence)
        if not _is_valid_timeline_event(subject, attribute, time_ref, action, sentence):
            continue

        events.append(
            {
                "subject": subject,
                "attribute": attribute,
                "value": str(fact.get("normalized_value") or fact.get("value") or "").strip().lower(),
                "time": time_ref,
                "action": action,
                "sentence": sentence,
            }
        )

    events.sort(key=lambda item: _timeline_key(item.get("time", "unspecified")))
    return events


def detect_timeline_variations(
    facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    contradiction_pairs = {
        tuple(sorted([str(item.get("sentence_1", "")).strip(), str(item.get("sentence_2", "")).strip()]))
        for item in contradictions
    }

    results: List[Dict[str, Any]] = []
    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            f1 = facts[i]
            f2 = facts[j]

            if str(f1.get("subject", "")).strip().lower() != str(f2.get("subject", "")).strip().lower():
                continue

            if str(f1.get("attribute", "")).strip().lower() != str(f2.get("attribute", "")).strip().lower():
                continue

            pair_key = tuple(sorted([str(f1.get("sentence", "")).strip(), str(f2.get("sentence", "")).strip()]))
            if pair_key in contradiction_pairs:
                continue

            t1 = extract_time_reference(str(f1.get("sentence", "")), fallback=str(f1.get("time") or ""))
            t2 = extract_time_reference(str(f2.get("sentence", "")), fallback=str(f2.get("time") or ""))
            if t1 == t2:
                continue

            results.append(
                {
                    "type": "Timeline Variation",
                    "sentence_1": str(f1.get("sentence", "")).strip(),
                    "sentence_2": str(f2.get("sentence", "")).strip(),
                    "time_1": t1,
                    "time_2": t2,
                    "explanation": "Statements occur at different times and are treated as timeline variation.",
                }
            )

    return results


def detect_timeline_conflicts(
    facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    contradiction_pairs = {
        tuple(sorted([str(item.get("sentence_1", "")).strip(), str(item.get("sentence_2", "")).strip()]))
        for item in contradictions
    }

    results: List[Dict[str, Any]] = []
    seen_pairs = set()

    for i in range(len(facts)):
        for j in range(i + 1, len(facts)):
            f1 = facts[i]
            f2 = facts[j]

            subject_1 = str(f1.get("subject", "")).strip().lower()
            subject_2 = str(f2.get("subject", "")).strip().lower()
            if not subject_1 or subject_1 != subject_2:
                continue

            sentence_1 = str(f1.get("sentence", "")).strip()
            sentence_2 = str(f2.get("sentence", "")).strip()
            pair_key = tuple(sorted([sentence_1, sentence_2]))
            if pair_key in contradiction_pairs or pair_key in seen_pairs:
                continue

            t1 = extract_time_reference(sentence_1, fallback=str(f1.get("time") or ""))
            t2 = extract_time_reference(sentence_2, fallback=str(f2.get("time") or ""))
            if not t1 or not t2 or t1 == "unspecified" or t2 == "unspecified" or t1 != t2:
                continue

            attr_1 = str(f1.get("attribute", "")).strip().lower()
            attr_2 = str(f2.get("attribute", "")).strip().lower()
            val_1 = str(f1.get("normalized_value") or f1.get("value") or "").strip().lower()
            val_2 = str(f2.get("normalized_value") or f2.get("value") or "").strip().lower()

            conflict_types: List[str] = []
            attribute = attr_1 if attr_1 else attr_2
            explanation = ""

            if attr_1 == "location" and attr_2 == "location" and val_1 and val_2 and val_1 != val_2:
                conflict_types = ["location_conflict", "timeline_conflict"]
                attribute = "location"
                explanation = "Same person appears in different locations at the same time."

            if attr_1 in {"employment", "role", "job"} and attr_2 in {"employment", "role", "job"} and val_1 and val_2 and val_1 != val_2:
                conflict_types = ["role_conflict", "timeline_conflict"]
                attribute = "role"
                explanation = "Same person has conflicting job roles at the same time."

            if not conflict_types:
                continue

            seen_pairs.add(pair_key)
            results.append(
                {
                    "subject": subject_1,
                    "attribute": attribute,
                    "value_1": val_1,
                    "value_2": val_2,
                    "sentence_1": sentence_1,
                    "sentence_2": sentence_2,
                    "fact_1": sentence_1,
                    "fact_2": sentence_2,
                    "conflict_type": conflict_types[0],
                    "conflict_types": conflict_types,
                    "time_context": t1,
                    "explanation": explanation,
                    "source_documents": _collect_documents(f1, f2),
                }
            )

    return results


def _timeline_key(value: str) -> tuple[int, str]:
    text = str(value).strip().lower()
    if text.isdigit() and len(text) == 4:
        return (0, text)
    if DATE_RE.match(text):
        return (1, text)
    order = {
        "previously": 2,
        "before": 3,
        "currently": 4,
        "later": 5,
        "after": 6,
        "unspecified": 7,
    }
    return (order.get(text, 8), text)


def _collect_documents(f1: Dict[str, Any], f2: Dict[str, Any]) -> List[str]:
    docs: List[str] = []
    for item in [f1.get("source_document"), f2.get("source_document")]:
        doc_name = str(item or "").strip()
        if doc_name and doc_name not in docs:
            docs.append(doc_name)
    return docs


def _extract_action(sentence: str) -> str:
    match = ACTION_RE.search(sentence.lower())
    return match.group(1) if match else ""


def _is_valid_timeline_event(subject: str, attribute: str, time_ref: str, action: str, sentence: str) -> bool:
    if not subject or not action:
        return False

    if attribute in {"unknown", "unspecified"}:
        return False

    if not time_ref or str(time_ref).strip().lower() == "unspecified":
        return False

    lowered = sentence.lower()
    if any(marker in lowered for marker in ["definition", "journal", "author bio", "editorial", "reference"]):
        return False

    return True
