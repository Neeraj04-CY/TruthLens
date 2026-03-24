from app.core.fact import Fact
from app.utils.time_utils import normalize_date, normalize_time_window
from app.utils.location_utils import normalize_location


def normalize_fact(fact: Fact) -> Fact:
    """Normalize time and location fields for consistent matching."""
    time = normalize_date(fact.time) if fact.time else None
    time_window = normalize_time_window(fact.time_window)
    location = normalize_location(fact.location) if fact.location else None

    return Fact(
        subject=fact.subject.strip().title(),
        predicate=fact.predicate.strip().lower(),
        object=fact.object.strip().title(),
        time=time,
        time_window=time_window,
        location=location,
        source=fact.source,
        confidence=fact.confidence,
        polarity=fact.polarity,
        meta=fact.meta,
    )