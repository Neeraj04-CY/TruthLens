from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.decision.decision_engine import compute_verdict, generate_decision_trace, select_top_fact
from app.extractor.extractor import extract_facts
from app.file_loader.docx_loader import extract_text_from_docx
from app.file_loader.pdf_loader import extract_text_from_pdf
from app.file_loader.txt_loader import extract_text_from_txt
from app.normalizer.semantic_normalizer import normalize_facts
from app.reasoner.contradiction_engine import detect_contradictions
from app.reasoner.fact_grouping import group_conflicts
from app.reasoner.resolution import generate_questions
from app.reasoner.timeline_engine import build_timeline, detect_timeline_conflicts, detect_timeline_variations
from app.reports.report_generator import generate_truth_report
from app.scorer.reliability_scorer import (
    compute_consistency_score,
    compute_reliability_score,
    score_facts,
)


router = APIRouter()


@router.get("/demo-scenarios")
def get_demo_scenarios() -> Dict[str, str]:
    return {
        "negation_demo": (
            "Rahul was present in the office at 10 AM.\n"
            "Rahul was not present in the office at 10 AM."
        ),
        "location_demo": (
            "Rahul was in Delhi at 9 AM.\n"
            "Rahul was in Mumbai at 9 AM."
        ),
        "heavy_contradiction_demo": (
            "Arjun never left his hometown.\n"
            "Arjun worked in Singapore for five years.\n"
            "Arjun is vegetarian.\n"
            "Arjun's favorite chicken dish is butter chicken.\n"
            "Arjun is unemployed.\n"
            "Arjun has 10 years of software engineer experience.\n"
            "Arjun has no siblings.\n"
            "Arjun has a younger brother.\n"
            "Arjun cannot speak English.\n"
            "Arjun is fluent in English.\n"
            "Arjun is 25 years old.\n"
            "Arjun was born 1990.\n"
            "Arjun graduated from college.\n"
            "Arjun never attended college.\n"
            "Arjun does not own a car.\n"
            "Arjun drives a car daily.\n"
            "Arjun wakes up at 4 AM every day.\n"
            "Arjun usually wakes up in the afternoon.\n"
            "Arjun hates technology.\n"
            "Arjun uses social media daily.\n"
            "Arjun enjoys long walks in the evening."
        ),
        "clean_demo": (
            "Rahul went to the office in the morning.\n"
            "Later he attended a meeting in the afternoon."
        ),
        "negation": (
            "Rahul was present in the office at 10 AM.\n"
            "Rahul was not present in the office at 10 AM."
        ),
        "location": (
            "Rahul was in Delhi at 9 AM.\n"
            "Rahul was in Mumbai at 9 AM."
        ),
        "clean": (
            "Rahul went to the office in the morning.\n"
            "Later he attended a meeting in the afternoon."
        ),
    }


@router.post("/analyze")
def analyze(payload: Dict[str, Any]) -> Dict[str, Any]:
    text = str(payload.get("text", "")).strip()
    if not text:
        return {
            "error": True,
            "presentation_summary": "Please enter statements to analyze.",
        }

    try:
        return run_full_pipeline(text)
    except Exception:
        return {
            "error": True,
            "presentation_summary": "System could not analyze the input.",
        }


@router.post("/analyze-files")
async def analyze_files(files: List[UploadFile] = File(...)) -> Dict[str, Any]:
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    extracted_facts: List[Dict[str, Any]] = []
    for file in files:
        content = await file.read()
        suffix = Path(file.filename or "").suffix.lower()
        filename = (file.filename or "unknown_document").strip() or "unknown_document"

        if suffix == ".pdf":
            extracted = extract_text_from_pdf(content)
        elif suffix == ".docx":
            extracted = extract_text_from_docx(content)
        elif suffix == ".txt":
            extracted = extract_text_from_txt(content)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

        if extracted.strip():
            extracted_facts.extend(extract_facts(extracted.strip(), source_document=filename))

    if not extracted_facts:
        raise HTTPException(status_code=400, detail="No readable text found in uploaded files")

    full_result = run_pipeline_from_facts(extracted_facts)
    result = _public_pipeline_result(full_result)
    document_stats = result["document_stats"]

    return {
        "verdict": result["verdict"],
        "reliability_score": result["reliability_score"],
        "grouped_conflicts": result["grouped_conflicts"],
        "most_likely_truth": result["top_fact"],
        "decision_trace": result["decision_trace"],
        "timeline": result["timeline"],
        "suggested_questions": result["suggested_questions"],
        "metrics": result["metrics"],
        "presentation_summary": result["presentation_summary"],
        "conflict_summary_table": result["conflict_summary_table"],
        "scored_facts": result["scored_facts"],
        "truth_report": result["truth_report"],
        "document_stats": document_stats,
        "contradiction_graph": result["contradiction_graph"],
        "conflict_types_summary": result["conflict_types_summary"],
        "debug_data": result["debug_data"],
    }


def run_full_pipeline(text: str) -> Dict[str, Any]:
    extracted_facts = extract_facts(text, source_document="text_input")
    return _public_pipeline_result(run_pipeline_from_facts(extracted_facts))


def run_pipeline_from_facts(extracted_facts: List[Dict[str, Any]]) -> Dict[str, Any]:
    facts = normalize_facts(extracted_facts)

    base_contradictions = detect_contradictions(facts)
    timeline_conflicts = detect_timeline_conflicts(facts, base_contradictions)
    contradictions = _dedupe_contradictions(base_contradictions + timeline_conflicts)
    grouped_conflicts = group_conflicts(contradictions)

    timeline = build_timeline(facts)
    timeline_variations = detect_timeline_variations(facts, contradictions)

    scored_facts = score_facts(facts, contradictions, timeline_variations)
    top_fact = select_top_fact(scored_facts, contradictions=contradictions, timeline_variations=timeline_variations)
    top_sentence = top_fact.get("sentence") if top_fact else "Uncertain"

    total_statements = len(facts)
    contradiction_count = len(contradictions)
    consistency_score = compute_consistency_score(total_statements, contradiction_count)
    reliability_score = compute_reliability_score(total_statements, contradictions, timeline_variations)
    verdict = compute_verdict(reliability_score, contradiction_count)

    decision_trace = generate_decision_trace(top_fact, contradictions)

    avg_confidence = (
        round(sum(float(item.get("score", 0.0)) for item in scored_facts) / len(scored_facts), 2)
        if scored_facts
        else 0.0
    )

    metrics = {
        "total_statements": total_statements,
        "total_attributes_detected": sum(
            1
            for fact in facts
            if fact.get("attribute") and str(fact.get("attribute", "")).strip().lower() not in {"unknown", "unspecified"}
        ),
        "contradictions": contradiction_count,
        "avg_confidence": avg_confidence,
        "most_conflicted_attribute": _most_conflicted_attribute(contradictions),
        "consistency_score": consistency_score,
        "timeline_variations": len(timeline_variations),
    }

    conflict_summary_table = _build_conflict_summary_table(contradictions)
    conflict_types_summary = _build_conflict_types_summary(contradictions)
    contradiction_graph = _build_contradiction_graph(facts, contradictions)
    document_stats = _build_document_stats(facts, contradictions, scored_facts)

    suggested_questions = generate_questions(
        facts,
        _to_legacy_conflicts(contradictions),
        timeline_variations,
    )

    presentation_summary = _presentation_summary(verdict, grouped_conflicts, top_sentence)

    truth_report = generate_truth_report(
        verdict=verdict,
        reliability_score=reliability_score,
        top_fact=top_sentence,
        grouped_conflicts=grouped_conflicts,
        contradiction_graph=contradiction_graph,
        conflict_types_summary=conflict_types_summary,
        timeline=timeline,
        document_stats=document_stats,
        decision_trace=decision_trace,
        suggested_questions=suggested_questions,
        metrics=metrics,
    )

    return {
        "verdict": verdict,
        "presentation_summary": presentation_summary,
        "top_fact": top_sentence,
        "reliability_score": reliability_score,
        "decision_trace": decision_trace,
        "metrics": metrics,
        "conflict_summary_table": conflict_summary_table,
        "grouped_conflicts": grouped_conflicts,
        "timeline_variations": timeline_variations,
        "suggested_questions": suggested_questions,
        "scored_facts": scored_facts,
        "timeline": timeline,
        "truth_report": truth_report,
        "document_stats": document_stats,
        "conflict_types_summary": conflict_types_summary,
        "contradiction_graph": contradiction_graph,
        "debug_data": {
            "extracted_facts": _filter_debug_facts(facts),
            "normalized_attributes": _build_normalized_attribute_view(facts),
            "detected_conflicts": contradictions,
        },
        "facts": facts,
        "contradictions": contradictions,
    }


def _to_legacy_conflict(conflict: Dict[str, Any]) -> Dict[str, Any]:
    conflict_types = conflict.get("conflict_types", [])
    primary = conflict_types[0] if conflict_types else "logical_conflict"
    return {
        "type": primary,
        "sentence_1": conflict.get("sentence_1", conflict.get("fact_1", "")),
        "sentence_2": conflict.get("sentence_2", conflict.get("fact_2", "")),
    }


def _to_legacy_conflicts(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    legacy: List[Dict[str, Any]] = []
    for conflict in contradictions:
        types = conflict.get("conflict_types", [])
        if not isinstance(types, list) or not types:
            legacy.append(_to_legacy_conflict(conflict))
            continue
        for conflict_type in types:
            legacy.append(
                {
                    "type": str(conflict_type),
                    "sentence_1": conflict.get("sentence_1", conflict.get("fact_1", "")),
                    "sentence_2": conflict.get("sentence_2", conflict.get("fact_2", "")),
                }
            )
    return legacy


def _most_conflicted_attribute(contradictions: List[Dict[str, Any]]) -> str:
    if not contradictions:
        return "none"

    counts: Dict[str, int] = {}
    for item in contradictions:
        attr = str(item.get("attribute", "unknown")).strip().lower() or "unknown"
        counts[attr] = counts.get(attr, 0) + 1

    ordered = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    return ordered[0][0]


def _build_conflict_summary_table(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    counts: Dict[str, int] = {}
    for item in contradictions:
        attr = str(item.get("attribute", "unknown")).strip().lower() or "unknown"
        if attr in {"unknown", "unspecified"}:
            continue
        counts[attr] = counts.get(attr, 0) + 1

    rows = [{"attribute": attribute, "conflicts": count} for attribute, count in counts.items()]
    rows.sort(key=lambda row: row["conflicts"], reverse=True)
    return rows


def _presentation_summary(verdict: str, grouped_conflicts: List[Dict[str, Any]], top_fact: str) -> str:
    if verdict == "High Confidence":
        return "No contradictions were detected. All statements are consistent, so the information is considered reliable."

    if verdict == "Moderate Confidence":
        return (
            "Some conflicting information was detected, but a subset of statements remained consistent. "
            "The system selected the most reliable statement using weighted contradiction reasoning."
        )

    attrs = [str(item.get("attribute", "")).replace("_", " ") for item in grouped_conflicts]
    joined = ", ".join(attrs[:3]) if attrs else "multiple categories"
    return (
        f"The system detected multiple contradictions across {joined}. "
        f"The most reliable statement selected was: '{top_fact}'."
    )


def _public_pipeline_result(result: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "verdict": result["verdict"],
        "presentation_summary": result["presentation_summary"],
        "top_fact": result["top_fact"],
        "reliability_score": result["reliability_score"],
        "decision_trace": result["decision_trace"],
        "metrics": result["metrics"],
        "conflict_summary_table": result["conflict_summary_table"],
        "grouped_conflicts": result["grouped_conflicts"],
        "timeline_variations": result["timeline_variations"],
        "suggested_questions": result["suggested_questions"],
        "scored_facts": result["scored_facts"],
        "timeline": result["timeline"],
        "truth_report": result["truth_report"],
        "document_stats": result["document_stats"],
        "conflict_types_summary": result["conflict_types_summary"],
        "contradiction_graph": result["contradiction_graph"],
        "debug_data": result["debug_data"],
    }


def _dedupe_contradictions(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    deduped: List[Dict[str, Any]] = []
    for item in contradictions:
        pair = tuple(sorted([str(item.get("sentence_1", "")).strip(), str(item.get("sentence_2", "")).strip()]))
        conflict_types = tuple(sorted(str(value) for value in item.get("conflict_types", [])))
        key = (pair, conflict_types)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    return deduped


def _build_document_stats(
    facts: List[Dict[str, Any]],
    contradictions: List[Dict[str, Any]],
    scored_facts: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    stats: Dict[str, Dict[str, Any]] = {}

    for fact in facts:
        name = str(fact.get("source_document") or "unknown_document").strip() or "unknown_document"
        stats.setdefault(name, {"document": name, "facts": 0, "contradictions": 0, "reliability": 0.0})
        stats[name]["facts"] += 1

    for contradiction in contradictions:
        docs = contradiction.get("source_documents") or []
        if not docs:
            continue
        for doc in docs:
            name = str(doc).strip()
            if not name:
                continue
            stats.setdefault(name, {"document": name, "facts": 0, "contradictions": 0, "reliability": 0.0})
            stats[name]["contradictions"] += 1

    reliability_by_document = _compute_document_reliability(scored_facts)
    for name, reliability in reliability_by_document.items():
        stats.setdefault(name, {"document": name, "facts": 0, "contradictions": 0, "reliability": 0.0})
        stats[name]["reliability"] = reliability

    ordered = sorted(stats.values(), key=lambda row: str(row.get("document", "")).lower())
    return ordered


def _compute_document_reliability(scored_facts: List[Dict[str, Any]]) -> Dict[str, float]:
    buckets: Dict[str, List[float]] = {}
    for fact in scored_facts:
        doc = str(fact.get("source_document") or "").strip()
        if not doc:
            continue
        buckets.setdefault(doc, []).append(float(fact.get("score", 0.0)))

    return {
        name: round(sum(scores) / len(scores), 2)
        for name, scores in buckets.items()
        if scores
    }


def _build_conflict_types_summary(contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    counts: Dict[str, int] = {}
    for item in contradictions:
        for conflict_type in item.get("conflict_types", []):
            key = str(conflict_type).strip().lower()
            if not key:
                continue
            counts[key] = counts.get(key, 0) + 1
    rows = [{"type": item[0], "count": item[1]} for item in counts.items()]
    rows.sort(key=lambda row: row["count"], reverse=True)
    return rows


def _build_contradiction_graph(facts: List[Dict[str, Any]], contradictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    conflict_groups = {
        (str(item.get("subject", "")).strip().lower(), str(item.get("attribute", "")).strip().lower())
        for item in contradictions
    }

    grouped: Dict[tuple[str, str], List[Dict[str, Any]]] = {}
    for fact in facts:
        key = (
            str(fact.get("subject", "")).strip().lower(),
            str(fact.get("attribute", "")).strip().lower(),
        )
        if not key[0] or key[1] in {"", "unknown", "unspecified"}:
            continue
        grouped.setdefault(key, []).append(fact)

    graph: List[Dict[str, Any]] = []
    for (subject, attribute), rows in grouped.items():
        values = {
            (
                str(row.get("normalized_value") or row.get("value") or "").strip().lower(),
                str(row.get("source_document") or "unknown").strip() or "unknown",
            )
            for row in rows
        }
        statements = [{"value": item[0], "source": item[1]} for item in sorted(values)]
        graph.append(
            {
                "subject": subject,
                "attribute": attribute,
                "statements": statements,
                "conflicts": (subject, attribute) in conflict_groups or len({item[0] for item in values}) > 1,
            }
        )

    graph.sort(key=lambda row: (row["subject"], row["attribute"]))
    return graph


def _filter_debug_facts(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    cleaned: List[Dict[str, Any]] = []
    for fact in facts:
        subject = str(fact.get("subject") or "").strip()
        attribute = str(fact.get("attribute") or "").strip().lower()
        value = str(fact.get("value") or "").strip()
        sentence = str(fact.get("sentence") or "").strip()

        if not subject or not attribute or attribute in {"unspecified", "unknown"}:
            continue
        if len(value) < 3:
            continue
        if len(sentence.split()) < 5:
            continue
        cleaned.append(fact)
    return cleaned


def _build_normalized_attribute_view(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for fact in facts:
        rows.append(
            {
                "subject": fact.get("subject"),
                "attribute": fact.get("attribute"),
                "normalized_value": fact.get("normalized_value"),
                "sentence": fact.get("sentence"),
                "source_document": fact.get("source_document"),
            }
        )
    return rows
