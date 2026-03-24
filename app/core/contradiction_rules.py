from __future__ import annotations

import re
from typing import Optional


SEMANTIC_MAP = {
    "employed": "employed",
    "has a job": "employed",
    "works as": "employed",
    "unemployed": "unemployed",
    "jobless": "unemployed",
    "vegetarian": "vegetarian",
    "eats chicken": "non_vegetarian",
    "non vegetarian": "non_vegetarian",
    "owns a car": "owns_car",
    "has a car": "owns_car",
    "does not own a car": "no_car",
    "speaks english": "english",
    "fluent in english": "english",
    "cannot speak english": "no_english",
    "graduated": "graduated",
    "has a degree": "graduated",
    "never attended college": "no_college",
    "high profits": "profit",
    "profitable": "profit",
    "losing money": "loss",
    "bankrupt": "bankrupt",
    "financially strong": "strong",
    "in debt": "debt",
    "wakes up at 4am": "early",
    "wakes up late": "late",
    "wakes up in the afternoon": "late",
    "lives in": "location",
    "worked in": "location_past",
}


VALUE_ATTRIBUTE_MAP = {
    "profit": "financial_state",
    "loss": "financial_state",
    "bankrupt": "financial_state",
    "strong": "financial_state",
    "debt": "financial_state",
    "growth": "financial_state",
    "employed": "career",
    "unemployed": "career",
    "vegetarian": "diet",
    "non_vegetarian": "diet",
    "english": "language",
    "no_english": "language",
    "owns_car": "asset",
    "no_car": "asset",
    "early": "wake_time",
    "late": "wake_time",
    "graduated": "education",
    "no_college": "education",
    "location": "location",
    "location_past": "location",
}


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
}


SEVERITY = {
    "financial_state": 0.40,
    "career": 0.30,
    "education": 0.30,
    "asset": 0.20,
    "diet": 0.20,
    "language": 0.20,
    "wake_time": 0.15,
    "location": 0.25,
}


def normalize_semantic_value(raw_value: str, sentence: str) -> str:
    lowered_sentence = sentence.lower()
    lowered_value = raw_value.lower()

    ordered_phrases = sorted(SEMANTIC_MAP.keys(), key=len, reverse=True)
    for phrase in ordered_phrases:
        normalized = SEMANTIC_MAP[phrase]
        pattern = rf"\b{re.escape(phrase)}\b"
        if re.search(pattern, lowered_sentence) or re.search(pattern, lowered_value):
            return normalized

    if lowered_value in SEMANTIC_MAP:
        return SEMANTIC_MAP[lowered_value]

    return lowered_value


def infer_attribute(attribute: str, normalized_value: str) -> str:
    normalized_attr = attribute.strip().lower()
    if normalized_attr in {"job", "career"}:
        return "career"
    if normalized_attr in {"education", "language", "asset", "diet", "wake_time", "location", "financial_state"}:
        return normalized_attr

    inferred = VALUE_ATTRIBUTE_MAP.get(normalized_value.strip().lower())
    if inferred:
        return inferred

    return normalized_attr if normalized_attr else "unknown"


def are_contradictory(value_1: str, value_2: str, attribute_1: str, attribute_2: str) -> bool:
    left = value_1.strip().lower()
    right = value_2.strip().lower()
    if not left or not right or left == right:
        return False

    if (left, right) in CONTRADICTION_MATRIX or (right, left) in CONTRADICTION_MATRIX:
        return True

    if attribute_1 == "location" and attribute_2 == "location":
        return left != right and not ({left, right} == {"location", "location_past"})

    return False


def contradiction_label(attribute: str) -> str:
    labels = {
        "financial_state": "Financial Conflict",
        "career": "Career Conflict",
        "education": "Education Conflict",
        "asset": "Asset Conflict",
        "diet": "Diet Conflict",
        "language": "Language Conflict",
        "wake_time": "Wake Time Conflict",
        "location": "Location Conflict",
    }
    return labels.get(attribute, "Logical Conflict")


def contradiction_explanation(attribute: str, value_1: str, value_2: str) -> str:
    readable = {
        "financial_state": "Financial information is inconsistent",
        "career": "Career information is inconsistent",
        "education": "Education information is inconsistent",
        "asset": "Asset information is inconsistent",
        "diet": "Diet information is inconsistent",
        "language": "Language information is inconsistent",
        "wake_time": "Wake-time information is inconsistent",
        "location": "Location information is inconsistent",
    }
    prefix = readable.get(attribute, "Information is inconsistent")
    left = _display_value(value_1)
    right = _display_value(value_2)
    return f"{prefix}: {left} vs {right}."


def semantic_attribute_from_values(value_1: str, value_2: str, fallback: Optional[str] = None) -> str:
    attr_1 = VALUE_ATTRIBUTE_MAP.get(value_1.strip().lower())
    attr_2 = VALUE_ATTRIBUTE_MAP.get(value_2.strip().lower())

    if attr_1 and attr_1 == attr_2:
        return attr_1
    if attr_1:
        return attr_1
    if attr_2:
        return attr_2
    return (fallback or "unknown").strip().lower()


def _display_value(value: str) -> str:
    mapping = {
        "no_college": "never attended college",
        "non_vegetarian": "non vegetarian",
        "no_english": "cannot speak english",
        "owns_car": "owns a car",
        "no_car": "does not own a car",
        "financial_state": "financial state",
    }
    lowered = value.strip().lower()
    return mapping.get(lowered, lowered.replace("_", " "))
