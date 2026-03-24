"""Problem Statement:
We ingest natural-language statements over time, convert them into structured facts, check each new fact
against prior knowledge for contradictions, and surface deterministic explanations while treating ML
confidence as assistive rather than decisive.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List

from app.core.extractor import extract_facts
from app.core.normalizer import normalize_fact
from app.core.reasoner import Reasoner, ContradictionType
from app.core.explanations import explain_contradictions
from app.memory.memory_inmemory import InMemoryMemory
from app.ml.scorer import score_fact


def run_canonical_flow() -> Dict[str, Any]:
    fact_extractor = extract_facts
    memory_store = InMemoryMemory()
    reasoner = Reasoner(memory_store)
    explanation_generator = explain_contradictions
    ml_scorer = score_fact

    inputs = [
        "Elena was in Madrid from 2024-04-01 to 2024-04-05.",
        "Elena met Raul in Madrid on 2024-04-02.",
        "Elena was not in Madrid on 2024-04-03.",
        "Elena was in Rome on 2024-04-03.",
    ]

    accumulated_facts: List[Dict[str, Any]] = []
    results: List[Dict[str, Any]] = []

    for idx, statement in enumerate(inputs, start=1):
        extracted = [normalize_fact(fact) for fact in fact_extractor(statement)]
        input_record: Dict[str, Any] = {
            "input_index": idx,
            "statement": statement,
            "facts": [],
            "contradictions": [],
        }

        for fact in extracted:
            prior_relevant = memory_store.query(fact.key())
            contradictions = reasoner.check_and_store(fact)

            accumulated_facts.append(
                {
                    "subject": fact.subject,
                    "predicate": fact.predicate,
                    "object": fact.object,
                    "time": fact.time,
                    "time_window": fact.time_window,
                    "location": fact.location,
                    "polarity": fact.polarity,
                    "source": fact.source,
                }
            )

            fact_entry = {
                "subject": fact.subject,
                "predicate": fact.predicate,
                "object": fact.object,
                "time": fact.time,
                "time_window": fact.time_window,
                "location": fact.location,
                "polarity": fact.polarity,
                "prior_fact_count": len(prior_relevant),
            }

            contradiction_entries: List[Dict[str, Any]] = []
            for other in contradictions:
                ctype = reasoner.contradiction_type(fact, other)
                severity = "high" if ctype in {
                    ContradictionType.NEGATION_CONFLICT,
                    ContradictionType.SPATIAL_CONFLICT,
                } else "medium"
                contradiction_entries.append(
                    {
                        "type": ctype,
                        "severity": severity,
                        "logic_decision": True,
                        "explanation": explanation_generator(fact, [other]),
                        "ml_confidence": ml_scorer(fact),
                        "conflict_with": {
                            "subject": other.subject,
                            "predicate": other.predicate,
                            "object": other.object,
                            "time": other.time,
                            "time_window": other.time_window,
                            "location": other.location,
                            "polarity": other.polarity,
                        },
                    }
                )

            input_record["facts"].append(fact_entry)
            input_record["contradictions"].extend(contradiction_entries)

        input_record["memory_size"] = len(accumulated_facts)
        results.append(input_record)

    return {
        "status": "completed",
        "inputs_processed": len(inputs),
        "results": results,
    }


if __name__ == "__main__":
    output = run_canonical_flow()
    print(json.dumps(output, indent=2, ensure_ascii=False))
