import re
from typing import List
from app.core.fact import Fact


DATE_RE = r"\d{4}-\d{2}-\d{2}"


def extract_facts(text: str) -> List[Fact]:
    """
    Naive rule-based extractor.
    Example: "Alice was in Paris on 2023-06-01."
    """
    facts: List[Fact] = []

    # Simple pattern: "<Subject> was in <Location> from <Date> to <Date>"
    pattern_range = rf"(\w+)\s+was\s+in\s+(\w+)\s+from\s+({DATE_RE})\s+to\s+({DATE_RE})"
    match_range = re.search(pattern_range, text)
    if match_range:
        subject, location, start_date, end_date = match_range.groups()
        facts.append(
            Fact(
                subject=subject,
                predicate="location_at_time",
                object=location,
                time_window=(start_date, end_date),
                location=location,
                source=text,
                confidence=0.8,
                polarity="asserted",
            )
        )

    # Simple pattern: "<Subject> was not in <Location> on <Date>"
    pattern_neg = rf"(\w+)\s+was\s+not\s+in\s+(\w+)\s+on\s+({DATE_RE})"
    match_neg = re.search(pattern_neg, text)
    if match_neg:
        subject, location, date = match_neg.groups()
        facts.append(
            Fact(
                subject=subject,
                predicate="location_at_time",
                object=location,
                time=date,
                location=location,
                source=text,
                confidence=0.8,
                polarity="negated",
            )
        )

    # Simple pattern: "<Subject> was in <Location> on <Date>"
    pattern = rf"(\w+)\s+was\s+in\s+(\w+)\s+on\s+({DATE_RE})"
    match = re.search(pattern, text)
    if match:
        subject, location, date = match.groups()
        facts.append(
            Fact(
                subject=subject,
                predicate="location_at_time",
                object=location,
                time=date,
                location=location,
                source=text,
                confidence=0.8,
                polarity="asserted",
            )
        )

    # Simple pattern: "<Subject> met <Object> in <Location> on <Date>"
    pattern2 = rf"(\w+)\s+met\s+(\w+)\s+in\s+(\w+)\s+on\s+({DATE_RE})"
    match2 = re.search(pattern2, text)
    if match2:
        subject, obj, location, date = match2.groups()
        facts.append(
            Fact(
                subject=subject,
                predicate="met",
                object=obj,
                time=date,
                location=location,
                source=text,
                confidence=0.75,
                polarity="asserted",
            )
        )

    return facts