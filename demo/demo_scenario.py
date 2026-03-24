from app.core.extractor import extract_facts
from app.core.normalizer import normalize_fact
from app.intelligence.contradiction_intelligence import ContradictionIntelligence, InternalGraphMemory
from app.intelligence.narrative_intelligence import NarrativeIntelligence
from app.intelligence.decision_intelligence import DecisionIntelligence


def run_executive_demo():
    """Executive intelligence briefing for entity trust assessment."""
    
    statements = [
        "Marcus was in Rotterdam on 2025-12-10.",
        "Marcus confirmed his presence in Rotterdam on 2025-12-10.",
        "Marcus was not in Rotterdam on 2025-12-10.",
        "Marcus was in Brussels on 2025-12-10.",
        "Marcus was in Rotterdam from 2025-12-09 to 2025-12-11.",
        "Marcus denied being in Rotterdam on 2025-12-10.",
    ]

    entity = "Marcus"
    
    internal = InternalGraphMemory()
    for statement in statements:
        for fact in extract_facts(statement):
            internal.ingest_fact(normalize_fact(fact))

    intel = ContradictionIntelligence(memory=internal)
    narrative = NarrativeIntelligence(internal)
    
    entity_report = intel.analyze_entity(entity)
    narrative_report = narrative.analyze_entity(entity)
    
    total_statements = len(statements)
    contradictions = entity_report["contradiction_count"]["total"]
    dominant_type = entity_report.get("dominant_contradiction_type", "none")
    trust_score = narrative_report["trust_score"]
    
    verdict, justification = _compute_verdict(trust_score, contradictions)
    
    print("="*60)
    print("ENTITY BRIEF")
    print("="*60)
    print(f"Entity: {entity}")
    print(f"Total statements processed: {total_statements}")
    print(f"Contradictions detected: {contradictions}")
    print(f"Dominant contradiction type: {dominant_type or 'none'}")
    print(f"Narrative trust score: {trust_score:.2f}")
    print()
    
    print("="*60)
    print("INTELLIGENCE FINDINGS")
    print("="*60)
    
    findings = _generate_findings(entity_report, narrative_report)
    for finding in findings:
        print(f"• {finding}")
    print()
    
    print("="*60)
    print("FINAL VERDICT")
    print("="*60)
    print(f"Status: {verdict}")
    print(f"Justification: {justification}")
    print("="*60)

    decision = DecisionIntelligence()
    decision_brief = decision.generate(entity_report, narrative_report)

    print()
    print("="*60)
    print("DECISION INTELLIGENCE BRIEF")
    print("="*60)
    print(f"Decision Status: {decision_brief.status}")
    print()
    print("Recommended Actions:")
    for action in decision_brief.actions:
        print(f"• {action.text} [{action.priority}] — {action.rationale}")
    print()
    print("Recovery Conditions:")
    for condition in decision_brief.recovery_conditions:
        print(f"• {condition}")
    print()
    print("Decision Rationale:")
    print(decision_brief.rationale)


def _compute_verdict(trust_score: float, contradictions: int) -> tuple[str, str]:
    """Deterministic verdict logic."""
    if trust_score < 0.3 or contradictions >= 2:
        return "UNRELIABLE", (
            "Multiple high-severity contradictions within overlapping time windows "
            "render this narrative unreliable."
        )
    elif trust_score < 0.6:
        return "QUESTIONABLE", (
            "Moderate inconsistencies detected; narrative requires additional verification."
        )
    else:
        return "TRUSTED", (
            "No significant contradictions detected; narrative consistency maintained."
        )


def _generate_findings(
    entity_report: dict,
    narrative_report: dict,
) -> list[str]:
    """Generate human-readable intelligence findings."""
    findings = []
    
    contradictions = entity_report["contradiction_count"]["total"]
    if contradictions > 0:
        findings.append(f"Detected {contradictions} contradictions across factual assertions")
    
    severity_dist = entity_report.get("severity_distribution", {})
    high_severity = severity_dist.get("high", 0)
    if high_severity > 0:
        findings.append(f"{high_severity} high-severity conflicts requiring immediate attention")
    
    drift = narrative_report.get("drift", [])
    if drift:
        findings.append(f"Narrative reversal detected in {len(drift)} assertion(s)")
    
    density = entity_report["temporal_density"]["max_in_window"]
    if density >= 2:
        window = entity_report["temporal_density"]["window_hours"]
        findings.append(f"Contradictions clustered within {window} hours")
    
    risk = entity_report["severity_weighted_risk"]["risk_score"]
    if risk >= 0.8:
        findings.append("Trust degradation accelerated by negation conflicts")
    
    clusters = entity_report.get("contradiction_clusters", [])
    if clusters:
        largest = max(clusters, key=lambda c: c["cluster_size"])
        if largest["cluster_size"] >= 2:
            findings.append(
                f"Largest contradiction cluster contains {largest['cluster_size']} events"
            )
    
    if not findings:
        findings.append("No contradictions or inconsistencies detected")
        findings.append("Narrative demonstrates temporal and logical consistency")
    
    return findings


if __name__ == "__main__":
    run_executive_demo()