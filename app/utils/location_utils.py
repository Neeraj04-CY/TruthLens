from typing import Optional


def normalize_location(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    return value.strip().title()


def locations_equivalent(a: Optional[str], b: Optional[str]) -> bool:
    if not a or not b:
        return False
    return normalize_location(a) == normalize_location(b)


def locations_overlap(a: Optional[str], b: Optional[str]) -> bool:
    return locations_equivalent(a, b)
