from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional, Tuple

from app.core.fact import Fact
from app.core.reasoner import contradiction_type as detect_contradiction_type
from app.memory.memory_neo4j import Neo4jMemoryStore


@dataclass(frozen=True)
class ContradictionRecord:
    contradiction_type: str
    severity: str
    start: Optional[datetime]
    end: Optional[datetime]


@dataclass(frozen=True)
class ContradictionEdge:
    event: Fact
    other_event: Fact
    contradiction_type: str
    severity: str


class InternalGraphMemory:
    """Internal graph memory that stores facts and contradiction edges in-process."""

    def __init__(self, facts: Optional[Iterable[Fact]] = None) -> None:
        self._facts: List[Fact] = []
        self._contradictions: List[ContradictionEdge] = []
        if facts:
            for fact in facts:
                self.ingest_fact(fact)

    def ingest_fact(self, fact: Fact) -> List[ContradictionEdge]:
        contradictions: List[ContradictionEdge] = []
        for prior in self._facts:
            ctype = detect_contradiction_type(fact, prior)
            if not ctype:
                continue
            severity = "high" if ctype in {"negation_conflict", "spatial_conflict"} else "medium"
            edge = ContradictionEdge(
                event=fact,
                other_event=prior,
                contradiction_type=ctype,
                severity=severity,
            )
            contradictions.append(edge)
            self._contradictions.append(edge)

        self._facts.append(fact)
        return contradictions

    def add_contradiction(
        self, fact_a: Fact, fact_b: Fact, contradiction_type: str, severity: str
    ) -> None:
        self._contradictions.append(
            ContradictionEdge(
                event=fact_a,
                other_event=fact_b,
                contradiction_type=contradiction_type,
                severity=severity,
            )
        )

    def get_facts(self, entity: str) -> List[Fact]:
        return [fact for fact in self._facts if fact.subject == entity]

    def get_contradictions(self, entity: str) -> List[Dict[str, Any]]:
        entries: List[Dict[str, Any]] = []
        for edge in self._contradictions:
            if edge.event.subject == entity:
                entries.append(
                    {
                        "event": edge.event,
                        "other_event": edge.other_event,
                        "type": edge.contradiction_type,
                        "severity": edge.severity,
                    }
                )
            elif edge.other_event.subject == entity:
                entries.append(
                    {
                        "event": edge.other_event,
                        "other_event": edge.event,
                        "type": edge.contradiction_type,
                        "severity": edge.severity,
                    }
                )
        return entries

    def graph_summary(self) -> Dict[str, Any]:
        entities = sorted({fact.subject for fact in self._facts})
        return {
            "entity_count": len(entities),
            "fact_count": len(self._facts),
            "contradiction_count": len(self._contradictions),
            "entities": entities,
        }


class ContradictionIntelligence:
    """Deterministic intelligence layer for contradiction patterns."""

    _SEVERITY_WEIGHTS: Dict[str, float] = {
        "high": 1.0,
        "medium": 0.6,
        "low": 0.3,
    }

    def __init__(
        self, memory: Optional[Neo4jMemoryStore | InternalGraphMemory] = None, default_window_hours: int = 48
    ) -> None:
        self._memory = memory or self._resolve_memory_backend()
        self._default_window_hours = default_window_hours

    def analyze_entity(self, entity: str, window_hours: Optional[int] = None) -> Dict[str, Any]:
        contradictions = self._load_contradictions(entity)
        count_report = self._contradiction_count(contradictions)
        severity_report = self._severity_distribution(contradictions)
        risk_report = self._severity_weighted_risk(contradictions)
        density_report = self._temporal_density(contradictions, window_hours or self._default_window_hours)
        clusters_report = self._contradiction_clusters(contradictions)
        overlap_report = self._time_window_overlaps(contradictions)
        dominant_type = self._dominant_contradiction_type(count_report)
        summary = self._intelligence_summary(
            entity=entity,
            contradictions=contradictions,
            count_report=count_report,
            risk_report=risk_report,
            density_report=density_report,
            clusters_report=clusters_report,
        )

        return {
            "entity": entity,
            "contradiction_count": count_report,
            "severity_distribution": severity_report,
            "severity_weighted_risk": risk_report,
            "temporal_density": density_report,
            "contradiction_clusters": clusters_report,
            "time_window_overlaps": overlap_report,
            "dominant_contradiction_type": dominant_type,
            "intelligence_summary": summary,
            "phase_notes": (
                "Contradictions are weak signals individually, but strong signals in aggregate. "
                "Our system analyzes contradiction patterns over time to surface entity-level risk "
                "and inconsistency trends."
            ),
            "generated_at": datetime.utcnow().isoformat() + "Z",
        }

    def top_risky_entities(self, limit: int) -> List[Dict[str, Any]]:
        scored: List[Dict[str, Any]] = []
        for entity in self._list_entities():
            report = self.analyze_entity(entity)
            scored.append(
                {
                    "entity": entity,
                    "risk_score": report["severity_weighted_risk"]["risk_score"],
                    "contradiction_total": report["contradiction_count"]["total"],
                }
            )

        scored.sort(
            key=lambda item: (item["risk_score"], item["contradiction_total"]),
            reverse=True,
        )
        return scored[:limit]

    def print_summary(self, entity: str) -> None:
        report = self.analyze_entity(entity)
        self._print_briefing(report)

    def _load_contradictions(self, entity: str) -> List[ContradictionRecord]:
        raw = self._memory.get_contradictions(entity)
        records: List[ContradictionRecord] = []
        seen: set[Tuple[str, str, str, str]] = set()

        for entry in raw:
            contradiction_type = (entry.get("type") or "unknown").lower()
            severity = self._normalize_severity(entry.get("severity"))
            start, end = self._contradiction_time_bounds(entry)

            a = entry.get("event")
            b = entry.get("other_event")
            key = self._pair_key(a, b, contradiction_type, severity)
            if key in seen:
                continue
            seen.add(key)
            records.append(
                ContradictionRecord(
                    contradiction_type=contradiction_type,
                    severity=severity,
                    start=start,
                    end=end,
                )
            )

        return records

    def _list_entities(self) -> List[str]:
        if isinstance(self._memory, InternalGraphMemory):
            summary = self._memory.graph_summary()
            return list(summary.get("entities", []))

        def _read(tx):
            result = tx.run("MATCH (e:Entity) RETURN DISTINCT e.name AS name ORDER BY name")
            return [row["name"] for row in result]

        with self._memory._driver.session(database=self._memory._database) as session:
            return session.execute_read(_read)

    def _contradiction_count(self, contradictions: List[ContradictionRecord]) -> Dict[str, Any]:
        by_type: Dict[str, int] = {}
        for record in contradictions:
            by_type[record.contradiction_type] = by_type.get(record.contradiction_type, 0) + 1

        return {
            "total": len(contradictions),
            "by_type": dict(sorted(by_type.items(), key=lambda item: item[0])),
        }

    def _severity_distribution(self, contradictions: List[ContradictionRecord]) -> Dict[str, int]:
        distribution: Dict[str, int] = {}
        for record in contradictions:
            distribution[record.severity] = distribution.get(record.severity, 0) + 1
        return dict(sorted(distribution.items(), key=lambda item: item[0]))

    def _severity_weighted_risk(self, contradictions: List[ContradictionRecord]) -> Dict[str, Any]:
        if not contradictions:
            return {
                "risk_score": 0.0,
                "total_weight": 0.0,
                "weights": dict(self._SEVERITY_WEIGHTS),
            }

        total_weight = 0.0
        for record in contradictions:
            total_weight += self._SEVERITY_WEIGHTS.get(record.severity, 0.0)

        max_possible = len(contradictions) * self._SEVERITY_WEIGHTS["high"]
        risk_score = min(1.0, total_weight / max_possible) if max_possible else 0.0

        return {
            "risk_score": round(risk_score, 4),
            "total_weight": round(total_weight, 4),
            "weights": dict(self._SEVERITY_WEIGHTS),
        }

    def _temporal_density(
        self, contradictions: List[ContradictionRecord], window_hours: int
    ) -> Dict[str, Any]:
        timestamps = sorted([record.start for record in contradictions if record.start])
        if not timestamps:
            return {
                "window_hours": window_hours,
                "max_in_window": 0,
                "bursts": [],
            }

        window = timedelta(hours=window_hours)
        start_idx = 0
        max_in_window = 0
        bursts: List[Dict[str, Any]] = []

        for end_idx, ts in enumerate(timestamps):
            while timestamps[start_idx] < ts - window:
                start_idx += 1
            count = end_idx - start_idx + 1
            if count > max_in_window:
                max_in_window = count
            if count >= 2:
                bursts.append(
                    {
                        "start": timestamps[start_idx].isoformat(),
                        "end": ts.isoformat(),
                        "count": count,
                    }
                )

        return {
            "window_hours": window_hours,
            "max_in_window": max_in_window,
            "bursts": bursts,
        }

    def _contradiction_clusters(
        self, contradictions: List[ContradictionRecord]
    ) -> List[Dict[str, Any]]:
        timed = [record for record in contradictions if record.start]
        timed.sort(key=lambda record: record.start or datetime.min)
        clusters: List[Dict[str, Any]] = []

        cluster_records: List[ContradictionRecord] = []
        cluster_start: Optional[datetime] = None
        cluster_end: Optional[datetime] = None

        def _flush_cluster() -> None:
            nonlocal cluster_records, cluster_start, cluster_end
            if not cluster_records:
                return
            clusters.append(self._cluster_summary(cluster_records, cluster_start, cluster_end))
            cluster_records = []
            cluster_start = None
            cluster_end = None

        for record in timed:
            record_start = record.start
            record_end = record.end or record.start
            if not cluster_records:
                cluster_records = [record]
                cluster_start = record_start
                cluster_end = record_end
                continue

            if record_start and cluster_end and record_start <= cluster_end:
                cluster_records.append(record)
                if record_end and record_end > cluster_end:
                    cluster_end = record_end
                continue

            _flush_cluster()
            cluster_records = [record]
            cluster_start = record_start
            cluster_end = record_end

        _flush_cluster()

        for record in contradictions:
            if record.start:
                continue
            clusters.append(self._cluster_summary([record], None, None))

        return clusters

    def _time_window_overlaps(self, contradictions: List[ContradictionRecord]) -> Dict[str, Any]:
        windows = [
            (record.start, record.end or record.start)
            for record in contradictions
            if record.start and (record.end or record.start)
        ]
        overlap_pairs = 0
        for idx, (start_a, end_a) in enumerate(windows):
            for start_b, end_b in windows[idx + 1 :]:
                if start_a and end_a and start_b and end_b:
                    if start_a <= end_b and start_b <= end_a:
                        overlap_pairs += 1
        return {
            "windowed_contradictions": len(windows),
            "overlap_pairs": overlap_pairs,
        }

    def _cluster_summary(
        self,
        records: List[ContradictionRecord],
        start: Optional[datetime],
        end: Optional[datetime],
    ) -> Dict[str, Any]:
        type_counts: Dict[str, int] = {}
        for record in records:
            type_counts[record.contradiction_type] = type_counts.get(record.contradiction_type, 0) + 1

        dominant_type = sorted(
            type_counts.items(), key=lambda item: (-item[1], item[0])
        )[0][0]

        return {
            "cluster_size": len(records),
            "dominant_type": dominant_type,
            "time_span": {
                "start": start.isoformat() if start else None,
                "end": end.isoformat() if end else None,
            },
        }

    def _intelligence_summary(
        self,
        entity: str,
        contradictions: List[ContradictionRecord],
        count_report: Dict[str, Any],
        risk_report: Dict[str, Any],
        density_report: Dict[str, Any],
        clusters_report: List[Dict[str, Any]],
    ) -> str:
        total = count_report["total"]
        risk = risk_report["risk_score"]
        max_burst = density_report["max_in_window"]

        if total == 0:
            return f"{entity} shows no stored contradictions and no observable inconsistency risk."

        dominant_type = "unknown"
        if count_report["by_type"]:
            dominant_type = max(count_report["by_type"].items(), key=lambda item: item[1])[0]

        cluster_phrase = ""
        if clusters_report:
            largest_cluster = max(clusters_report, key=lambda cluster: cluster["cluster_size"])
            if largest_cluster["cluster_size"] >= 2:
                time_span = largest_cluster.get("time_span", {})
                if time_span.get("start") and time_span.get("end"):
                    cluster_phrase = (
                        f" The largest cluster spans {time_span['start']} to {time_span['end']} "
                        f"with {largest_cluster['cluster_size']} contradictions."
                    )
                else:
                    cluster_phrase = (
                        f" The largest cluster contains {largest_cluster['cluster_size']} contradictions."
                    )

        risk_label = "moderate"
        if risk >= 0.8 or total >= 5:
            risk_label = "high"
        elif risk <= 0.3 and total <= 2:
            risk_label = "low"

        burst_phrase = ""
        if max_burst >= 3:
            burst_phrase = (
                f" A burst of {max_burst} contradictions within {density_report['window_hours']} hours "
                "was detected."
            )

        why_phrase = (
            " Contradictions exist because overlapping time windows and conflicting assertions were detected."
            if total > 0
            else " No contradictions were detected because no overlapping conflicting assertions were recorded."
        )

        return (
            f"{entity} shows {total} contradictions with a {risk_label} inconsistency risk. "
            f"Dominant contradiction type: {dominant_type}."
            f"{burst_phrase}{cluster_phrase}{why_phrase}"
        )

    @staticmethod
    def _normalize_severity(severity: Optional[str]) -> str:
        if not severity:
            return "low"
        return severity.strip().lower()

    @staticmethod
    def _memory_from_env() -> Neo4jMemoryStore:
        uri = os.getenv("NEO4J_URI")
        user = os.getenv("NEO4J_USER")
        password = os.getenv("NEO4J_PASSWORD")
        database = os.getenv("NEO4J_DATABASE")

        missing = [
            name
            for name, value in (
                ("NEO4J_URI", uri),
                ("NEO4J_USER", user),
                ("NEO4J_PASSWORD", password),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(
                "Missing Neo4j connection environment variables: " + ", ".join(missing)
            )

        return Neo4jMemoryStore(uri=uri, user=user, password=password, database=database or None)

    def _resolve_memory_backend(self) -> Neo4jMemoryStore | InternalGraphMemory:
        logger = logging.getLogger(__name__)
        try:
            memory = self._memory_from_env()
            self._validate_neo4j_connection(memory)
            logger.info("Using Neo4j backend for contradiction intelligence.")
            return memory
        except Exception as exc:
            logger.warning(
                "Neo4j unavailable, falling back to InternalGraphMemory: %s", exc
            )
            return InternalGraphMemory()

    @staticmethod
    def _validate_neo4j_connection(memory: Neo4jMemoryStore) -> None:
        def _read(tx):
            result = tx.run("RETURN 1 AS ok")
            return result.single()["ok"]

        with memory._driver.session(database=memory._database) as session:
            session.execute_read(_read)

    @staticmethod
    def _dominant_contradiction_type(count_report: Dict[str, Any]) -> Optional[str]:
        if not count_report.get("by_type"):
            return None
        return max(count_report["by_type"].items(), key=lambda item: item[1])[0]

    @staticmethod
    def _print_briefing(report: Dict[str, Any]) -> None:
        print("\nCONTRADICTION INTELLIGENCE BRIEF")
        print("-" * 40)
        print(f"Entity: {report['entity']}")
        print(f"Generated: {report['generated_at']}")
        print("\nSignals")
        count = report["contradiction_count"]
        print(f"- Total contradictions: {count['total']}")
        print(f"- By type: {count['by_type']}")
        print(f"- Severity distribution: {report['severity_distribution']}")
        print(f"- Dominant type: {report['dominant_contradiction_type']}")
        print(
            f"- Risk score: {report['severity_weighted_risk']['risk_score']} "
            f"(weight={report['severity_weighted_risk']['total_weight']})"
        )
        print(
            f"- Temporal density: max {report['temporal_density']['max_in_window']} in "
            f"{report['temporal_density']['window_hours']}h"
        )
        print(f"- Time-window overlaps: {report['time_window_overlaps']}")
        print(f"- Clusters: {report['contradiction_clusters']}")
        print("\nAssessment")
        print(report["intelligence_summary"])
        print("\nPhase Notes")
        print(report["phase_notes"])

    @staticmethod
    def _pair_key(
        event_a: Any, event_b: Any, contradiction_type: str, severity: str
    ) -> Tuple[str, str, str, str]:
        def _fact_key(fact: Any) -> str:
            if not fact:
                return ""
            return "|".join(
                [
                    str(getattr(fact, "subject", "")),
                    str(getattr(fact, "predicate", "")),
                    str(getattr(fact, "object", "")),
                    str(getattr(fact, "time", "")),
                    str(getattr(fact, "time_window", "")),
                    str(getattr(fact, "location", "")),
                    str(getattr(fact, "polarity", "")),
                ]
            )

        a_key = _fact_key(event_a)
        b_key = _fact_key(event_b)
        ordered = "||".join(sorted([a_key, b_key]))
        return (ordered, contradiction_type, severity, "v1")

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

    def _contradiction_time_bounds(self, entry: Dict[str, Any]) -> Tuple[Optional[datetime], Optional[datetime]]:
        event = entry.get("event")
        other = entry.get("other_event")

        start_candidates: List[datetime] = []
        end_candidates: List[datetime] = []

        for fact in (event, other):
            if not fact:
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
