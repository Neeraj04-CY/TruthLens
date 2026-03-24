from __future__ import annotations

from typing import Any, Dict, List


def group_conflicts(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for item in contradictions:
        attribute = str(item.get("attribute", "unknown")).strip().lower() or "unknown"
        if attribute in {"unknown", "unspecified"}:
            continue
        grouped.setdefault(attribute, []).append(item)

    result: List[Dict[str, Any]] = []
    for attribute, items in grouped.items():
        statements: List[str] = []
        for item in items:
            for sentence in [item.get("sentence_1", ""), item.get("sentence_2", "")]:
                text = str(sentence).strip()
                if text and text not in statements:
                    statements.append(text)

        label = f"{attribute.replace('_', ' ').upper()} CONFLICT"
        result.append(
            {
                "attribute": attribute,
                "group": label,
                "items": items,
                "statements": statements,
                "count": len(items),
            }
        )

    result.sort(key=lambda row: row["group"])
    return result
