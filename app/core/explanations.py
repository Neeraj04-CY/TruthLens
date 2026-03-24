from typing import List
from app.core.fact import Fact
from app.core.reasoner import contradiction_type, ContradictionType
from app.utils.time_utils import format_time_window


def explain_contradictions(new_fact: Fact, contradictions: List[Fact]) -> str:
    lines = []
    new_time = format_time_window(new_fact.time, new_fact.time_window)

    for old in contradictions:
        old_time = format_time_window(old.time, old.time_window)
        ctype = contradiction_type(new_fact, old)
        if ctype == ContradictionType.NEGATION_CONFLICT:
            lines.append(
                "Contradiction (negation): "
                f"{new_fact.subject} {new_fact.predicate} {new_fact.object} at {new_time} "
                f"overlaps with a negated claim at {old_time}. Both cannot be true in the same time window."
            )
        elif ctype == ContradictionType.SPATIAL_CONFLICT:
            lines.append(
                "Contradiction (spatial): "
                f"{new_fact.subject} {new_fact.predicate} at {new_time} in {new_fact.object} "
                f"conflicts with {old.object} at {old_time}. The time windows overlap, so both locations cannot be true."
            )
        else:
            lines.append(
                "Contradiction: "
                f"{new_fact.subject} {new_fact.predicate} at {new_time} conflicts with a prior claim at {old_time}."
            )

    return "\n".join(lines)