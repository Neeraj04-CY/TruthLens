from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from app.core.fact import Fact
from app.core.reasoner import contradiction_type as detect_contradiction_type
from app.intelligence.contradiction_intelligence import InternalGraphMemory


@dataclass(frozen=True)
class Narrative:
    subject: str
    predicate: str
    facts: List[Fact]
    start: Optional[datetime]
    end: Optional[datetime]
    dominant_value: Optional[str]
    dominant_polarity: Optional[str]


@dataclass(frozen=True)
class NarrativeDrift:
    predicate: str
    from_value: Optional[str]
    to_value: Optional[str]
    direction: str
    magnitude: float
    start: Optional[str]
    end: Optional[str]


class NarrativeIntelligence:
    """Narrative-level trust intelligence over InternalGraphMemory."""

    _SEVERITY_WEIGHTS: Dict[str, float] = {
        "high": 1.0,
        "medium": 0.6,
        "low": 0.3,
    }

    def __init__(self, memory: InternalGraphMemory, window_hours: int = 48) -> None:
        if not isinstance(memory, InternalGraphMemory):
            raise RuntimeError("NarrativeIntelligence requires InternalGraphMemory only.")
        self._memory = memory
        self._window_hours = window_hours

    def analyze_entity(self, entity: str) -> Dict[str, str | float | List[NarrativeDrift] | List[Narrative]]:
        facts = self._memory.get_facts(entity)
        narratives = self._build_narratives(facts)
        contradictions = self._memory.get_contradictions(entity)
        drift = self.detect_narrative_drift(entity, narratives)
        trust_score, trust_notes = self._trust_score(entity, facts, contradictions, drift)

        report = {
            "entity": entity,
            "narratives": narratives,
            "drift": drift,
            "trust_score": trust_score,
            "trust_notes": trust_notes,
            "summary": self._narrative_summary(entity, narratives, drift, trust_score),
            "explanation": self._explain(entity, facts, contradictions, drift, trust_score),
        }
        return report

    def print_report(self, entity: str) -> None:
        report = self.analyze_entity(entity)

        print("\nNARRATIVE TRUST INTELLIGENCE BRIEF")
        print("-" * 44)
        print(f"Entity: {report['entity']}")

        print("\nNarrative Summary")
        print(report["summary"])

        print("\nDrift Analysis")
        drift = report["drift"]
        if drift:
            for idx, item in enumerate(drift, start=1):
                print(
                    f"{idx}. {item.predicate}: {item.direction} "
                    f"({item.from_value} -> {item.to_value}), magnitude={item.magnitude:.2f}"
                )
        else:
            print("No narrative drift detected.")

        print("\nTrust Assessment")
        print(f"Trust score: {report['trust_score']:.2f}")
        for note in report["trust_notes"]:
            print(f"- {note}")

        print("\nExplanation")
        print(report["explanation"])

    def detect_narrative_drift(
        self, entity: str, narratives: Optional[List[Narrative]] = None
    ) -> List[NarrativeDrift]:
        if narratives is None:
            narratives = self._build_narratives(self._memory.get_facts(entity))

        drift_events: List[NarrativeDrift] = []

        contradictions = self._memory.get_contradictions(entity)
        for entry in contradictions:
            event = entry.get("event")
            other = entry.get("other_event")
            if not isinstance(event, Fact) or not isinstance(other, Fact):
                continue
            if event.subject != entity and other.subject != entity:
                continue

            start, end = self._contradiction_time_bounds(entry)
            direction = self._drift_direction_from_facts(event, other)
            magnitude = self._drift_magnitude_from_facts(event, other)

            drift_events.append(
                NarrativeDrift(
                    predicate=event.predicate,
                    from_value=other.object,
                    to_value=event.object,
                    direction=direction,
                    magnitude=magnitude,
                    start=start.isoformat() if start else None,
                    end=end.isoformat() if end else None,
                )
            )

        grouped: Dict[str, List[Narrative]] = {}
        for narrative in narratives:
            grouped.setdefault(narrative.predicate, []).append(narrative)

        for predicate, items in grouped.items():
            ordered = sorted(items, key=lambda n: n.start or datetime.min)
            for prior, current in zip(ordered, ordered[1:]):
                if prior.dominant_value == current.dominant_value and (
                    prior.dominant_polarity == current.dominant_polarity
                ):
                    continue

                direction = self._drift_direction(prior, current)
                magnitude = self._drift_magnitude(prior, current)
                drift_events.append(
                    NarrativeDrift(
                        predicate=predicate,
                        from_value=prior.dominant_value,
                        to_value=current.dominant_value,
                        direction=direction,
                        magnitude=magnitude,
                        start=prior.start.isoformat() if prior.start else None,
                        end=current.end.isoformat() if current.end else None,
                    )
                )

        return drift_events

    def _build_narratives(self, facts: List[Fact]) -> List[Narrative]:
        grouped: Dict[Tuple[str, str], List[Fact]] = {}
        for fact in facts:
            grouped.setdefault((fact.subject, fact.predicate), []).append(fact)

        narratives: List[Narrative] = []
        for (subject, predicate), entries in grouped.items():
            clusters = self._cluster_by_time(entries)
            for cluster in clusters:
                start, end = self._cluster_time_span(cluster)
                dominant_value = self._dominant_value(cluster)
                dominant_polarity = self._dominant_polarity(cluster)
                narratives.append(
                    Narrative(
                        subject=subject,
                        predicate=predicate,
                        facts=cluster,
                        start=start,
                        end=end,
                        dominant_value=dominant_value,
                        dominant_polarity=dominant_polarity,
                    )
                )

        return narratives

    def _cluster_by_time(self, facts: List[Fact]) -> List[List[Fact]]:
        sorted_facts = sorted(facts, key=lambda f: self._fact_start(f) or datetime.min)
        clusters: List[List[Fact]] = []
        current: List[Fact] = []
        current_end: Optional[datetime] = None

        for fact in sorted_facts:
            start = self._fact_start(fact)
            end = self._fact_end(fact) or start
            if not current:
                current = [fact]
                current_end = end
                continue

            if start and current_end and start <= current_end:
                current.append(fact)
                if end and end > current_end:
                    current_end = end
                continue

            clusters.append(current)
            current = [fact]
            current_end = end

        if current:
            clusters.append(current)

        return clusters

    def _fact_start(self, fact: Fact) -> Optional[datetime]:
        if fact.time_window:
            return self._parse_time(fact.time_window[0])
        if fact.time:
            return self._parse_time(fact.time)
        return None

    def _fact_end(self, fact: Fact) -> Optional[datetime]:
        if fact.time_window:
            return self._parse_time(fact.time_window[1])
        if fact.time:
            return self._parse_time(fact.time)
        return None

    def _cluster_time_span(self, facts: List[Fact]) -> Tuple[Optional[datetime], Optional[datetime]]:
        starts = [self._fact_start(fact) for fact in facts if self._fact_start(fact)]
        ends = [self._fact_end(fact) for fact in facts if self._fact_end(fact)]
        start = min(starts) if starts else None
        end = max(ends) if ends else start
        return start, end

    def _dominant_value(self, facts: List[Fact]) -> Optional[str]:
        counts: Dict[str, int] = {}
        for fact in facts:
            counts[fact.object] = counts.get(fact.object, 0) + 1
        if not counts:
            return None
        return max(counts.items(), key=lambda item: item[1])[0]

    def _dominant_polarity(self, facts: List[Fact]) -> Optional[str]:
        counts: Dict[str, int] = {}
        for fact in facts:
            counts[fact.polarity] = counts.get(fact.polarity, 0) + 1
        if not counts:
            return None
        return max(counts.items(), key=lambda item: item[1])[0]

    def _drift_direction(self, prior: Narrative, current: Narrative) -> str:
        if prior.dominant_polarity != current.dominant_polarity:
            return f"{prior.dominant_polarity}->{current.dominant_polarity}"
        if prior.predicate == "location_at_time":
            return "location shift"
        return "value shift"

    def _drift_direction_from_facts(self, event: Fact, other: Fact) -> str:
        if event.polarity != other.polarity:
            return f"{other.polarity}->{event.polarity}"
        if event.predicate == "location_at_time" and event.object != other.object:
            return "location shift"
        return "value shift"

    def _drift_magnitude(self, prior: Narrative, current: Narrative) -> float:
        delta = 0.5
        if prior.dominant_polarity != current.dominant_polarity:
            delta += 0.5
        if prior.dominant_value != current.dominant_value:
            delta += 0.5
        return min(1.0, delta)

    def _drift_magnitude_from_facts(self, event: Fact, other: Fact) -> float:
        delta = 0.4
        if event.polarity != other.polarity:
            delta += 0.4
        if event.object != other.object:
            delta += 0.4
        return min(1.0, delta)

    def _trust_score(
        self,
        entity: str,
        facts: List[Fact],
        contradictions: List[Dict[str, object]],
        drift: List[NarrativeDrift],
    ) -> Tuple[float, List[str]]:
        total_facts = max(1, len(facts))
        total_contradictions = len(contradictions)
        frequency = total_contradictions / total_facts

        total_weight = 0.0
        for entry in contradictions:
            total_weight += self._SEVERITY_WEIGHTS.get(str(entry.get("severity", "low")), 0.3)
        severity_score = total_weight / max(1.0, total_contradictions)

        density = self._temporal_density(contradictions)
        clustering_score = min(1.0, density / 3.0)

        reversal_score = min(1.0, len(drift) / 2.0)

        penalty = (frequency * 0.4) + (severity_score * 0.3) + (clustering_score * 0.2) + (reversal_score * 0.3)
        trust = max(0.0, 1.0 - penalty)

        notes = [
            f"Contradiction frequency: {frequency:.2f} ({total_contradictions} of {len(facts)} facts)",
            f"Severity impact: {severity_score:.2f}",
            f"Temporal clustering: {density} contradictions within {self._window_hours}h",
            f"Narrative reversals: {len(drift)}",
        ]
        if total_contradictions == 0:
            notes.append("No contradictions detected; trust is stabilized.")
        else:
            notes.append("Trust degrades as contradictions accumulate over the timeline.")

        return trust, notes

    def _temporal_density(self, contradictions: List[Dict[str, object]]) -> int:
        timestamps = []
        for entry in contradictions:
            start, _ = self._contradiction_time_bounds(entry)
            if start:
                timestamps.append(start)

        timestamps.sort()
        if not timestamps:
            return 0

        window = timedelta(hours=self._window_hours)
        start_idx = 0
        max_in_window = 0
        for end_idx, ts in enumerate(timestamps):
            while timestamps[start_idx] < ts - window:
                start_idx += 1
            count = end_idx - start_idx + 1
            if count > max_in_window:
                max_in_window = count
        return max_in_window

    def _narrative_summary(
        self,
        entity: str,
        narratives: List[Narrative],
        drift: List[NarrativeDrift],
        trust_score: float,
    ) -> str:
        if not narratives:
            return f"No narrative history available for {entity}."

        predicates = sorted({n.predicate for n in narratives})
        drift_count = len(drift)
        return (
            f"{entity} has {len(narratives)} narrative segments across {len(predicates)} predicates. "
            f"Detected {drift_count} narrative drift event(s). Trust score: {trust_score:.2f}."
        )

    def _explain(
        self,
        entity: str,
        facts: List[Fact],
        contradictions: List[Dict[str, object]],
        drift: List[NarrativeDrift],
        trust_score: float,
    ) -> str:
        if not facts:
            return f"No facts were observed for {entity}, so trust remains undetermined."

        if contradictions:
            dominant_type = self._dominant_contradiction_type(contradictions)
            return (
                f"Trust degraded because {len(contradictions)} contradictions surfaced with dominant "
                f"pattern '{dominant_type}', including {len(drift)} narrative reversal(s). "
                f"Temporal clustering accelerated the decline, pushing trust to {trust_score:.2f}."
            )

        return (
            f"No contradictions were observed for {entity}; narrative consistency remains intact, "
            f"so trust is stable at {trust_score:.2f}."
        )

    def _dominant_contradiction_type(self, contradictions: List[Dict[str, object]]) -> str:
        counts: Dict[str, int] = {}
        for entry in contradictions:
            ctype = str(entry.get("type", "unknown"))
            counts[ctype] = counts.get(ctype, 0) + 1
        return max(counts.items(), key=lambda item: item[1])[0]

    def _contradiction_time_bounds(
        self, entry: Dict[str, object]
    ) -> Tuple[Optional[datetime], Optional[datetime]]:
        event = entry.get("event")
        other = entry.get("other_event")

        start_candidates: List[datetime] = []
        end_candidates: List[datetime] = []

        for fact in (event, other):
            if not isinstance(fact, Fact):
                continue
            if fact.time_window:
                start = self._parse_time(fact.time_window[0])
                end = self._parse_time(fact.time_window[1])
                if start:
                    start_candidates.append(start)
                if end:
                    end_candidates.append(end)
            elif fact.time:
                ts = self._parse_time(fact.time)
                if ts:
                    start_candidates.append(ts)
                    end_candidates.append(ts)

        start = min(start_candidates) if start_candidates else None
        end = max(end_candidates) if end_candidates else start
        return start, end

    @staticmethod
    def _parse_time(value: Optional[str]) -> Optional[datetime]:
        if not value:
            return None
        cleaned = value.strip()
        if cleaned.endswith("Z"):
            cleaned = cleaned[:-1] + "+00:00"
        try:
            return datetime.fromisoformat(cleaned)
        except ValueError:
            try:
                return datetime.fromisoformat(cleaned + "T00:00:00")
            except ValueError:
                return None
