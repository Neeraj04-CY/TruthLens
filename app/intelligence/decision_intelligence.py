from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class DecisionAction:
    text: str
    priority: str
    rationale: str


@dataclass(frozen=True)
class DecisionBrief:
    status: str
    actions: List[DecisionAction]
    recovery_conditions: List[str]
    rationale: str


class DecisionIntelligence:
    """Deterministic decision intelligence layer over narrative intelligence outputs."""

    def generate(self, entity_report: Dict, narrative_report: Dict) -> DecisionBrief:
        trust_score = float(narrative_report.get("trust_score", 1.0))
        contradictions = int(entity_report.get("contradiction_count", {}).get("total", 0))
        severity_dist = entity_report.get("severity_distribution", {})
        high_severity = int(severity_dist.get("high", 0))
        temporal_density = int(entity_report.get("temporal_density", {}).get("max_in_window", 0))
        window_hours = int(entity_report.get("temporal_density", {}).get("window_hours", 48))
        drift_count = len(narrative_report.get("drift", []))

        status = self._decision_status(
            trust_score=trust_score,
            contradictions=contradictions,
            high_severity=high_severity,
            temporal_density=temporal_density,
            drift_count=drift_count,
        )

        actions = self._recommended_actions(
            status=status,
            trust_score=trust_score,
            contradictions=contradictions,
            high_severity=high_severity,
            temporal_density=temporal_density,
            drift_count=drift_count,
            window_hours=window_hours,
        )
        recovery_conditions = self._recovery_conditions(
            status=status,
            window_hours=window_hours,
        )
        rationale = self._rationale(
            status=status,
            trust_score=trust_score,
            contradictions=contradictions,
            high_severity=high_severity,
            temporal_density=temporal_density,
            drift_count=drift_count,
            window_hours=window_hours,
        )

        return DecisionBrief(
            status=status,
            actions=actions,
            recovery_conditions=recovery_conditions,
            rationale=rationale,
        )

    @staticmethod
    def _decision_status(
        trust_score: float,
        contradictions: int,
        high_severity: int,
        temporal_density: int,
        drift_count: int,
    ) -> str:
        if trust_score < 0.3 or high_severity >= 2 or temporal_density >= 3 or drift_count >= 2:
            return "UNRELIABLE"
        if trust_score < 0.6 or contradictions >= 1 or temporal_density >= 2 or drift_count >= 1:
            return "QUESTIONABLE"
        return "TRUSTED"

    @staticmethod
    def _recommended_actions(
        status: str,
        trust_score: float,
        contradictions: int,
        high_severity: int,
        temporal_density: int,
        drift_count: int,
        window_hours: int,
    ) -> List[DecisionAction]:
        if status == "UNRELIABLE":
            return [
                DecisionAction(
                    text="Escalate to senior review and suspend automated approvals.",
                    priority="HIGH",
                    rationale=(
                        f"High-severity contradictions ({high_severity}) and rapid clustering "
                        f"within {window_hours} hours indicate elevated risk."
                    ),
                ),
                DecisionAction(
                    text="Require independent verification of all location and timeline claims.",
                    priority="HIGH",
                    rationale="Narrative reversals undermine the integrity of core assertions.",
                ),
                DecisionAction(
                    text="Flag related entities and transactions for enhanced monitoring.",
                    priority="MEDIUM",
                    rationale="Contradictions may propagate across connected records.",
                ),
            ]

        if status == "QUESTIONABLE":
            return [
                DecisionAction(
                    text="Increase monitoring cadence and limit automation scope.",
                    priority="MEDIUM",
                    rationale=(
                        f"Trust score {trust_score:.2f} with {contradictions} contradictions "
                        "signals instability."
                    ),
                ),
                DecisionAction(
                    text="Request clarification on conflicting statements from the source.",
                    priority="MEDIUM",
                    rationale="Resolving contradictions early can prevent escalation.",
                ),
                DecisionAction(
                    text="Review narrative drift indicators at the next update window.",
                    priority="LOW",
                    rationale="Drift signals require confirmation before escalation.",
                ),
            ]

        return [
            DecisionAction(
                text="Maintain standard monitoring and automated decision flow.",
                priority="LOW",
                rationale="No material contradictions or drift detected.",
            ),
            DecisionAction(
                text="Schedule periodic trust reassessment at regular intervals.",
                priority="LOW",
                rationale="Sustained consistency preserves trust posture.",
            ),
        ]

    @staticmethod
    def _recovery_conditions(status: str, window_hours: int) -> List[str]:
        if status == "UNRELIABLE":
            return [
                f"No contradictions recorded for the next {window_hours * 2} hours.",
                "No narrative reversals across two consecutive statements.",
                "Consistent location assertions within overlapping time windows.",
            ]
        if status == "QUESTIONABLE":
            return [
                f"Reduce contradiction clustering to 1 or fewer within {window_hours} hours.",
                "Provide corroborated statements that align with prior narrative.",
                "Stabilize key predicates without reversals for two updates.",
            ]
        return [
            "Sustain zero contradictions over the next review cycle.",
            "Maintain consistent predicates across updates.",
        ]

    @staticmethod
    def _rationale(
        status: str,
        trust_score: float,
        contradictions: int,
        high_severity: int,
        temporal_density: int,
        drift_count: int,
        window_hours: int,
    ) -> str:
        if status == "UNRELIABLE":
            return (
                f"Trust is critically degraded (score {trust_score:.2f}) with {contradictions} contradictions, "
                f"including {high_severity} high-severity conflicts. Clustering of {temporal_density} contradictions "
                f"within {window_hours} hours and {drift_count} narrative reversals signal persistent instability."
            )
        if status == "QUESTIONABLE":
            return (
                f"Trust is weakened (score {trust_score:.2f}) due to {contradictions} contradictions and "
                f"{drift_count} narrative reversals. Temporal clustering remains elevated, warranting closer oversight."
            )
        return (
            f"Trust remains stable (score {trust_score:.2f}) with no material contradiction clustering or drift. "
            "Current evidence supports continued confidence."
        )
