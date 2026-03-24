from __future__ import annotations

from typing import Any, Dict, List


def generate_truth_report(
    verdict: str,
    reliability_score: float,
    top_fact: str,
    grouped_conflicts: List[Dict[str, Any]],
    contradiction_graph: List[Dict[str, Any]],
    conflict_types_summary: List[Dict[str, Any]],
    timeline: List[Dict[str, Any]],
    document_stats: List[Dict[str, Any]],
    decision_trace: Dict[str, Any],
    suggested_questions: List[str],
    metrics: Dict[str, Any],
) -> str:
    lines: List[str] = [
        "TRUTH REPORT",
        f"Verdict: {verdict}",
        f"Reliability Score: {reliability_score:.2f}",
        f"Most Likely Truth: {top_fact}",
        "",
        "Conflict Types Summary:",
    ]

    if not conflict_types_summary:
        lines.append("- No contradictions detected")
    else:
        for row in conflict_types_summary:
            lines.append(f"- {row.get('type')}: {row.get('count', 0)}")

    lines.append("")
    lines.append("Contradiction Graph:")
    if not contradiction_graph:
        lines.append("- No contradiction graph entries")
    else:
        for node in contradiction_graph[:30]:
            statement_values = [str(item.get("value", "")) for item in node.get("statements", []) if str(item.get("value", "")).strip()]
            connector = " vs ".join(statement_values) if statement_values else "none"
            marker = "conflict" if bool(node.get("conflicts")) else "consistent"
            lines.append(f"- {node.get('subject')} -> {connector} ({marker})")

    lines.append("")
    lines.append("Timeline of Events:")
    if not timeline:
        lines.append("- No timeline events extracted")
    else:
        for event in timeline[:20]:
            lines.append(f"- {event.get('time')}: {event.get('sentence')}")

    lines.append("")
    lines.append("Per Document Analysis:")
    if not document_stats:
        lines.append("- No per-document statistics available")
    else:
        for row in document_stats:
            lines.append(
                f"- {row.get('document')}: facts={row.get('facts', 0)}, contradictions={row.get('contradictions', 0)}, reliability={row.get('reliability', 0.0)}"
            )

    lines.append("")
    lines.append("Decision Trace:")
    lines.append(f"- Selected Statement: {decision_trace.get('selected_statement', 'Uncertain')}")
    lines.append(f"- Score: {decision_trace.get('score', 0.0)}")
    lines.append(f"- Reason: {decision_trace.get('reason', '')}")

    lines.append("")
    lines.append("Suggested Questions:")
    if suggested_questions:
        for question in suggested_questions:
            lines.append(f"- {question}")
    else:
        lines.append("- No suggested questions")

    lines.append("")
    lines.append("Metrics:")
    for key, value in metrics.items():
        lines.append(f"- {key}: {value}")

    return "\n".join(lines)
