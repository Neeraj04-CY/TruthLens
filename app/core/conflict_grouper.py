from __future__ import annotations

from typing import Any, Dict, List


def group_conflicts(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    groups: Dict[str, List[Dict[str, Any]]] = {}

    for conflict in contradictions:
        attribute = str(conflict.get("attribute", "general")).strip().lower() or "general"
        groups.setdefault(attribute, []).append(conflict)

    grouped_output: List[Dict[str, Any]] = []
    for attribute, value in groups.items():
        statements = _collect_unique_statements(value)
        grouped_output.append(
            {
                "attribute": attribute,
                "group": f"{_label_for_attribute(attribute).upper()} CONFLICT",
                "items": value,
                "statements": statements,
                "count": len(value),
            }
        )

    grouped_output.sort(key=lambda item: item["group"])
    return grouped_output


def _collect_unique_statements(conflicts: List[Dict[str, Any]]) -> List[str]:
    ordered: List[str] = []
    for conflict in conflicts:
        for sentence in [
            str(conflict.get("sentence_1", conflict.get("fact_1", ""))).strip(),
            str(conflict.get("sentence_2", conflict.get("fact_2", ""))).strip(),
        ]:
            if sentence and sentence not in ordered:
                ordered.append(sentence)
    return ordered


def _label_for_attribute(attribute: str) -> str:
    labels = {
        "job": "career",
        "tech_usage": "technology",
        "wake_time": "wake time",
    }
    return labels.get(attribute, attribute)
