from __future__ import annotations

import re
from typing import Iterable, Optional


CONTRADICTION_MATRIX = {
    ("employed", "unemployed"),
    ("vegetarian", "non_vegetarian"),
    ("owns_car", "no_car"),
    ("english", "no_english"),
    ("graduated", "no_college"),
    ("profit", "loss"),
    ("profit", "bankrupt"),
    ("strong", "bankrupt"),
    ("growth", "bankrupt"),
    ("early", "late"),
    ("rich", "poor"),
    ("alive", "dead"),
    ("married", "single"),
    ("guilty", "innocent"),
    ("increase", "decrease"),
    ("accept", "reject"),
    ("success", "failure"),
    ("growth", "decline"),
    ("strong", "weak"),
    ("open", "closed"),
    ("win", "lose"),
    ("legal", "illegal"),
    ("bankrupt", "profitable"),
    ("expanding", "closing"),
    ("owner", "renter"),
    ("true", "false"),
    ("hire", "fire"),
    ("fluent", "cannot_speak"),
    ("has_siblings", "no_siblings"),
    ("bankrupt", "financially_strong"),
}


OPPOSITE_TERMS = {
    "profit": "loss",
    "loss": "profit",
    "rich": "poor",
    "poor": "rich",
    "employed": "unemployed",
    "unemployed": "employed",
    "alive": "dead",
    "dead": "alive",
    "married": "single",
    "single": "married",
    "guilty": "innocent",
    "innocent": "guilty",
    "increase": "decrease",
    "decrease": "increase",
    "accept": "reject",
    "reject": "accept",
    "success": "failure",
    "failure": "success",
    "growth": "decline",
    "decline": "growth",
    "strong": "weak",
    "weak": "strong",
    "open": "closed",
    "closed": "open",
    "win": "lose",
    "lose": "win",
    "legal": "illegal",
    "illegal": "legal",
    "bankrupt": "profitable",
    "profitable": "bankrupt",
    "expanding": "closing",
    "closing": "expanding",
    "owner": "renter",
    "renter": "owner",
    "true": "false",
    "false": "true",
    "hire": "fire",
    "fire": "hire",
    "fluent": "cannot_speak",
    "cannot_speak": "fluent",
    "has_siblings": "no_siblings",
    "no_siblings": "has_siblings",
    "financially_strong": "bankrupt",
}


SEVERITY = {
    "financial_state": 0.40,
    "employment": 0.30,
    "language": 0.25,
    "family": 0.25,
    "role": 0.30,
    "education": 0.30,
    "location": 0.25,
    "time": 0.20,
    "asset": 0.20,
    "relationship": 0.20,
    "legal_status": 0.25,
    "health_status": 0.20,
    "ownership": 0.20,
    "company_status": 0.25,
    "business_growth": 0.25,
    "statement_truth": 0.25,
    "event_status": 0.20,
    "unknown": 0.20,
}


def contradiction_type_for_attribute(attribute: str) -> str:
    mapping = {
        "financial_state": "financial_conflict",
        "employment": "role_conflict",
        "language": "language_conflict",
        "family": "family_conflict",
        "role": "role_conflict",
        "education": "semantic_conflict",
        "location": "location_conflict",
        "time": "time_conflict",
        "asset": "semantic_conflict",
        "relationship": "semantic_conflict",
        "legal_status": "semantic_conflict",
        "health_status": "semantic_conflict",
        "ownership": "semantic_conflict",
        "company_status": "financial_conflict",
        "business_growth": "financial_conflict",
        "statement_truth": "semantic_conflict",
        "event_status": "semantic_conflict",
    }
    return mapping.get(attribute, "logical_conflict")


def values_contradict(value_1: str, value_2: str) -> bool:
    left = value_1.strip().lower()
    right = value_2.strip().lower()
    if not left or not right or left == right:
        return False
    if (left, right) in CONTRADICTION_MATRIX or (right, left) in CONTRADICTION_MATRIX:
        return True

    return have_opposite_meaning(left, right)


def have_opposite_meaning(value_1: str, value_2: str) -> bool:
    tokens_1 = set(_tokenize_terms(value_1))
    tokens_2 = set(_tokenize_terms(value_2))
    if not tokens_1 or not tokens_2:
        return False

    for token in tokens_1:
        opposite = OPPOSITE_TERMS.get(token)
        if opposite and opposite in tokens_2:
            return True

    for token in tokens_2:
        opposite = OPPOSITE_TERMS.get(token)
        if opposite and opposite in tokens_1:
            return True

    return False


def detect_numeric_conflict(value_1: str, value_2: str) -> bool:
    numbers_1 = _extract_numbers(value_1)
    numbers_2 = _extract_numbers(value_2)
    if not numbers_1 or not numbers_2:
        return False
    return numbers_1 != numbers_2


def is_location_contradiction(
    value_1: str,
    value_2: str,
    time_1: Optional[str],
    time_2: Optional[str],
) -> bool:
    if not value_1 or not value_2 or value_1 == value_2:
        return False
    if not time_1 or not time_2:
        return False
    return str(time_1).strip().lower() == str(time_2).strip().lower()


def contradiction_explanation(attribute: str, value_1: str, value_2: str) -> str:
    prefixes = {
        "financial_state": "Financial information is inconsistent",
        "employment": "Employment information is inconsistent",
        "language": "Language information is inconsistent",
        "family": "Family information is inconsistent",
        "role": "Role information is inconsistent",
        "education": "Education information is inconsistent",
        "location": "Location information is inconsistent",
        "time": "Time information is inconsistent",
        "asset": "Asset information is inconsistent",
        "relationship": "Relationship information is inconsistent",
        "legal_status": "Legal status information is inconsistent",
        "health_status": "Health status information is inconsistent",
        "ownership": "Ownership information is inconsistent",
        "company_status": "Company status information is inconsistent",
        "business_growth": "Business growth information is inconsistent",
        "statement_truth": "Statement truth information is inconsistent",
        "event_status": "Event status information is inconsistent",
    }
    pretty = {
        "no_college": "never attended college",
        "no_english": "cannot speak english",
        "non_vegetarian": "non vegetarian",
        "no_car": "does not own a car",
        "owns_car": "owns a car",
    }

    v1 = pretty.get(value_1, value_1.replace("_", " "))
    v2 = pretty.get(value_2, value_2.replace("_", " "))
    prefix = prefixes.get(attribute, "Information is inconsistent")
    return f"{prefix}: {v1} vs {v2}."


def _extract_numbers(value: str) -> list[str]:
    return re.findall(r"\d+(?:\.\d+)?", value)


def _tokenize_terms(value: str) -> Iterable[str]:
    text = value.replace("_", " ").lower()
    for token in re.findall(r"[a-zA-Z]+", text):
        yield token
