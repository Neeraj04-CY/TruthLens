from typing import Any, Dict, List


def format_output(
    results: List[Dict[str, Any]],
    statement_scores: List[Dict[str, Any]] | None = None,
    truth_resolution: Dict[str, Any] | None = None,
    trust_verdict: Dict[str, str] | None = None,
    conflict_groups: List[Dict[str, Any]] | None = None,
    timeline_variations: List[Dict[str, Any]] | None = None,
    questions: List[str] | None = None,
) -> str:
    statement_scores = statement_scores or []
    truth_resolution = truth_resolution or {
        "status": "uncertain",
        "top_statements": [],
        "top_score": 0.0,
        "reason": "No resolution available.",
    }
    trust_verdict = trust_verdict or {
        "level": "Low Confidence",
        "explanation": "No trust verdict available.",
    }
    conflict_groups = conflict_groups or []
    timeline_variations = timeline_variations or []
    questions = questions or []

    output = ""

    if not results:
        output += "\n✔ No contradictions detected.\n"
    else:
        output += "\n=== CONTRADICTION REPORT ===\n"

        for i, r in enumerate(results, 1):
            output += f"\n[{i}] Type: {r['type']}"
            output += f"\nConfidence: {r['confidence']}"
            output += f"\nSentence 1: {r['sentence_1']}"
            output += f"\nSentence 2: {r['sentence_2']}"
            output += f"\nExplanation: {r['explanation']}"
            output += "\n" + "-" * 50

    output += "\n\n=== MOST LIKELY TRUTH ===\n"
    if truth_resolution.get("status") == "uncertain":
        output += "Uncertain"
    else:
        for statement in truth_resolution.get("top_statements", []):
            output += f"- {statement}\n"
        output = output.rstrip("\n")

    output += "\n\n=== REASONING ===\n"
    if results:
        output += f"- Detected {len(results)} contradiction(s) across the provided statements.\n"
    else:
        output += "- No conflicts were detected, so confidence remained high.\n"
    output += f"- {truth_resolution.get('reason', 'Resolution generated from deterministic scoring.')}"

    output += "\n\n=== TRUST VERDICT ===\n"
    output += f"{trust_verdict.get('level', 'Low Confidence')}\n"
    output += trust_verdict.get("explanation", "No trust explanation available.")

    output += "\n\n=== CONFLICT GROUPS ===\n"
    if conflict_groups:
        for i, group in enumerate(conflict_groups, 1):
            output += f"Group {i}:\n"
            output += f"Topic: {group.get('topic', 'Unknown Topic')}\n"
            output += "Statements:\n"
            for statement in group.get("statements", []):
                output += f"- {statement}\n"
            output += f"Summary:\n{group.get('summary', 'No summary available.')}\n"
            output += "-" * 50 + "\n"
        output = output.rstrip("\n")
    else:
        output += "No conflict groups generated."

    if timeline_variations:
        output += "\n\n=== TIMELINE VARIATIONS ===\n"
        for i, variation in enumerate(timeline_variations, 1):
            output += (
                f"[{i}] {variation.get('sentence_1')}  <->  {variation.get('sentence_2')} "
                f"({variation.get('time_1')} vs {variation.get('time_2')})\n"
            )
        output = output.rstrip("\n")

    output += "\n\n=== ALL STATEMENT SCORES ===\n"
    if statement_scores:
        for i, item in enumerate(statement_scores, 1):
            output += f"[{i}] {item['statement']} -> {item['score']}\n"
        output = output.rstrip("\n")
    else:
        output += "No statements available for scoring."

    output += "\n\n=== SUGGESTED QUESTIONS ===\n"
    for q in questions:
        output += f"- {q}\n"
    output = output.rstrip("\n")

    return output
