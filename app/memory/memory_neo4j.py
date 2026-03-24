from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from app.core.fact import Fact
from app.memory.memory_base import MemoryBase

try:
    from neo4j import GraphDatabase
except ImportError as exc:  # pragma: no cover - driver presence depends on environment
    raise ImportError(
        "Neo4j driver not installed. Install with 'pip install neo4j'."
    ) from exc


class Neo4jMemory(MemoryBase):
    """Neo4j-backed memory store for facts and contradictions."""

    def __init__(self, uri: str, user: str, password: str, database: Optional[str] = None):
        self._driver = GraphDatabase.driver(uri, auth=(user, password))
        self._database = database

    def close(self) -> None:
        self._driver.close()

    def __enter__(self) -> "Neo4jMemory":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def store(self, fact: Fact) -> None:
        self.add_fact(fact)

    def query(self, key: str) -> List[Fact]:
        subject, predicate = self._split_key(key)
        if not subject or not predicate:
            return []
        return self.get_relevant_facts(subject, predicate, None)

    def add_fact(self, fact: Fact) -> None:
        event_id = str(uuid4())
        start, end = self._resolve_time_window(fact)
        location = fact.location

        def _write(tx) -> None:
            tx.run(
                """
                MERGE (e:Entity {name: $entity})
                CREATE (ev:Event {
                    id: $event_id,
                    event_type: $event_type,
                    value: $value,
                    confidence: $confidence,
                    polarity: $polarity,
                    source: $source
                })
                MERGE (e)-[:ASSERTED]->(ev)
                WITH ev
                FOREACH (_ IN CASE WHEN $start IS NOT NULL AND $end IS NOT NULL THEN [1] ELSE [] END |
                    MERGE (tw:TimeWindow {start: $start, end: $end})
                    MERGE (ev)-[:AT_TIME]->(tw)
                )
                WITH ev
                FOREACH (_ IN CASE WHEN $location IS NOT NULL THEN [1] ELSE [] END |
                    MERGE (loc:Location {name: $location})
                    MERGE (ev)-[:AT_LOCATION]->(loc)
                )
                """,
                entity=fact.subject,
                event_id=event_id,
                event_type=fact.predicate,
                value=fact.object,
                confidence=fact.confidence,
                polarity=fact.polarity,
                source=fact.source,
                start=start,
                end=end,
                location=location,
            )

        self._execute_write(_write)

    def add_contradiction(
        self,
        fact_a: Fact,
        fact_b: Fact,
        contradiction_type: str,
        severity: str,
    ) -> None:
        a_start, a_end = self._resolve_time_window(fact_a)
        b_start, b_end = self._resolve_time_window(fact_b)

        def _write(tx) -> None:
            tx.run(
                """
                MATCH (ea:Entity {name: $a_entity})-[:ASSERTED]->(a:Event {
                    event_type: $a_event_type,
                    value: $a_value,
                    polarity: $a_polarity
                })
                OPTIONAL MATCH (a)-[:AT_TIME]->(atw:TimeWindow)
                OPTIONAL MATCH (a)-[:AT_LOCATION]->(aloc:Location)
                WITH a, atw, aloc
                WHERE (
                    ($a_start IS NULL AND $a_end IS NULL AND atw IS NULL)
                    OR (atw.start = $a_start AND atw.end = $a_end)
                )
                AND (
                    ($a_location IS NULL AND aloc IS NULL)
                    OR aloc.name = $a_location
                )
                MATCH (eb:Entity {name: $b_entity})-[:ASSERTED]->(b:Event {
                    event_type: $b_event_type,
                    value: $b_value,
                    polarity: $b_polarity
                })
                OPTIONAL MATCH (b)-[:AT_TIME]->(btw:TimeWindow)
                OPTIONAL MATCH (b)-[:AT_LOCATION]->(bloc:Location)
                WITH a, b, btw, bloc
                WHERE (
                    ($b_start IS NULL AND $b_end IS NULL AND btw IS NULL)
                    OR (btw.start = $b_start AND btw.end = $b_end)
                )
                AND (
                    ($b_location IS NULL AND bloc IS NULL)
                    OR bloc.name = $b_location
                )
                MERGE (a)-[r:CONTRADICTS]-(b)
                SET r.type = $ctype,
                    r.severity = $severity
                """,
                a_entity=fact_a.subject,
                a_event_type=fact_a.predicate,
                a_value=fact_a.object,
                a_polarity=fact_a.polarity,
                a_start=a_start,
                a_end=a_end,
                a_location=fact_a.location,
                b_entity=fact_b.subject,
                b_event_type=fact_b.predicate,
                b_value=fact_b.object,
                b_polarity=fact_b.polarity,
                b_start=b_start,
                b_end=b_end,
                b_location=fact_b.location,
                ctype=contradiction_type,
                severity=severity,
            )

        self._execute_write(_write)

    def get_relevant_facts(
        self,
        entity: str,
        event: str,
        time_window: Optional[Tuple[str, str]],
    ) -> List[Fact]:
        start, end = self._normalize_time_window(time_window)

        def _read(tx):
            result = tx.run(
                """
                MATCH (e:Entity {name: $entity})-[:ASSERTED]->(ev:Event {event_type: $event})
                OPTIONAL MATCH (ev)-[:AT_TIME]->(tw:TimeWindow)
                OPTIONAL MATCH (ev)-[:AT_LOCATION]->(loc:Location)
                WITH e, ev, tw, loc
                WHERE (
                    $start IS NULL OR $end IS NULL
                    OR (
                        tw IS NOT NULL
                        AND date(tw.start) <= date($end)
                        AND date(tw.end) >= date($start)
                    )
                )
                RETURN e.name AS entity, ev, tw, loc
                """,
                entity=entity,
                event=event,
                start=start,
                end=end,
            )
            return [self._row_to_fact(row) for row in result]

        return self._execute_read(_read)

    def get_contradictions(self, entity: str) -> List[Dict[str, Any]]:
        def _read(tx):
            result = tx.run(
                """
                MATCH (e:Entity {name: $entity})-[:ASSERTED]->(ev:Event)
                MATCH (ev)-[r:CONTRADICTS]-(other:Event)
                MATCH (oe:Entity)-[:ASSERTED]->(other)
                OPTIONAL MATCH (ev)-[:AT_TIME]->(tw:TimeWindow)
                OPTIONAL MATCH (other)-[:AT_TIME]->(otw:TimeWindow)
                OPTIONAL MATCH (ev)-[:AT_LOCATION]->(loc:Location)
                OPTIONAL MATCH (other)-[:AT_LOCATION]->(oloc:Location)
                RETURN e.name AS entity, ev, tw, loc, oe.name AS other_entity, other, otw, oloc, r
                """,
                entity=entity,
            )
            entries: List[Dict[str, Any]] = []
            for row in result:
                ev_fact = self._row_to_fact(
                    {"entity": row["entity"], "ev": row["ev"], "tw": row["tw"], "loc": row["loc"]}
                )
                other_fact = self._row_to_fact(
                    {
                        "entity": row["other_entity"],
                        "ev": row["other"],
                        "tw": row["otw"],
                        "loc": row["oloc"],
                    }
                )
                rel = row["r"]
                entries.append(
                    {
                        "event": ev_fact,
                        "other_event": other_fact,
                        "type": rel.get("type"),
                        "severity": rel.get("severity"),
                    }
                )
            return entries

        return self._execute_read(_read)

    def _execute_write(self, fn):
        with self._driver.session(database=self._database) as session:
            return session.execute_write(fn)

    def _execute_read(self, fn):
        with self._driver.session(database=self._database) as session:
            return session.execute_read(fn)

    @staticmethod
    def _split_key(key: str) -> Tuple[Optional[str], Optional[str]]:
        parts = key.split("|", 1)
        if len(parts) != 2:
            return None, None
        subject = parts[0].strip() or None
        predicate = parts[1].strip() or None
        return subject, predicate

    @staticmethod
    def _normalize_time_window(
        window: Optional[Tuple[str, str]]
    ) -> Tuple[Optional[str], Optional[str]]:
        if not window:
            return None, None
        start, end = window
        return start, end

    @staticmethod
    def _resolve_time_window(fact: Fact) -> Tuple[Optional[str], Optional[str]]:
        if fact.time_window:
            return fact.time_window
        if fact.time:
            return fact.time, fact.time
        return None, None

    def _row_to_fact(self, row: Dict[str, Any]) -> Fact:
        ev = row["ev"]
        tw = row.get("tw")
        loc = row.get("loc")
        subject = row.get("entity") or ""
        start = tw["start"] if tw else None
        end = tw["end"] if tw else None
        time_window = (start, end) if start and end else None
        time = start if start == end else None
        location = loc["name"] if loc else None
        return Fact(
            subject=subject,
            predicate=ev["event_type"],
            object=ev["value"],
            time=time,
            time_window=time_window,
            location=location,
            source=ev.get("source"),
            confidence=ev.get("confidence", 1.0),
            polarity=ev.get("polarity", "asserted"),
        )


class Neo4jMemoryStore(Neo4jMemory):
    """Alias for Neo4jMemory to match naming expectations."""