from __future__ import annotations

from typing import Any, Dict, List, Tuple


def group_facts_by_subject_time(facts: List[Dict[str, Any]]) -> Dict[Tuple[str, str], List[Dict[str, Any]]]:
    grouped: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for fact in facts:
        key = (fact.get("subject") or "", fact.get("time") or "unknown")
        grouped.setdefault(key, []).append(fact)
    return grouped


def group_conflicts(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    grouped: Dict[Tuple[str, str], Dict[str, Any]] = {}

    for contradiction in contradictions:
        subject = contradiction.get("subject") or "unknown"
        time = contradiction.get("time") or "unknown time"
        key = (subject, time)
        if key not in grouped:
            grouped[key] = {
                "topic": f"{subject.title()} location at {time}",
                "statements": [],
                "type": [],
            }

        ctype = _normalize_type(contradiction.get("type", "Logical Conflict"))
        if ctype not in grouped[key]["type"]:
            grouped[key]["type"].append(ctype)

        for sentence_key in ("sentence_1", "sentence_2"):
            sentence = contradiction.get(sentence_key)
            if sentence and sentence not in grouped[key]["statements"]:
                grouped[key]["statements"].append(sentence)

    groups = list(grouped.values())
    for group in groups:
        types = ", ".join(group["type"]) if group["type"] else "logical_conflict"
        group["summary"] = (
            f"{len(group['statements'])} statement(s) conflict under {group['topic']} "
            f"with type(s): {types}."
        )

    groups.sort(key=lambda item: item["topic"])
    return groups


def _normalize_type(conflict_type: str) -> str:
    return conflict_type.strip().lower().replace(" ", "_")
