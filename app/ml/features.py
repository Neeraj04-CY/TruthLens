from typing import Dict
from app.core.fact import Fact


def extract_features(fact: Fact) -> Dict[str, float]:
    has_time = 1.0 if (fact.time or fact.time_window) else 0.0
    has_location = 1.0 if fact.location else 0.0
    is_negated = 1.0 if fact.polarity == "negated" else 0.0
    has_source = 1.0 if fact.source else 0.0

    return {
        "confidence": float(fact.confidence),
        "has_time": has_time,
        "has_location": has_location,
        "is_negated": is_negated,
        "has_source": has_source,
    }
