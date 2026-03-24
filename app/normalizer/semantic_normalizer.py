from __future__ import annotations

import re
from typing import Any, Dict, List


SEMANTIC_MAP = {
    "has a job": "employed",
    "works as": "employed",
    "works": "employed",
    "employed": "employed",
    "unemployed": "unemployed",
    "jobless": "unemployed",
    "high profits": "profit",
    "profitable": "profit",
    "profit": "profit",
    "losing money": "loss",
    "loss": "loss",
    "bankrupt": "bankrupt",
    "financially strong": "strong",
    "in debt": "debt",
    "hidden debt": "debt",
    "vegetarian": "vegetarian",
    "eats chicken": "non_vegetarian",
    "non vegetarian": "non_vegetarian",
    "owns a car": "owns_car",
    "has a car": "owns_car",
    "does not own a car": "no_car",
    "speaks english": "english",
    "fluent in english": "english",
    "cannot speak english": "no_english",
    "cannot speak": "cannot_speak",
    "fluent": "fluent",
    "graduated": "graduated",
    "has a degree": "graduated",
    "never attended college": "no_college",
    "wakes up at 4am": "early",
    "wakes up in the morning": "early",
    "morning": "early",
    "wakes up late": "late",
    "wakes up in the afternoon": "late",
    "afternoon": "late",
    "lives in": "location",
    "worked in": "location_past",
    "rich": "rich",
    "poor": "poor",
    "alive": "alive",
    "dead": "dead",
    "married": "married",
    "single": "single",
    "guilty": "guilty",
    "innocent": "innocent",
    "increase": "increase",
    "decrease": "decrease",
    "accept": "accept",
    "reject": "reject",
    "success": "success",
    "failure": "failure",
    "growth": "growth",
    "decline": "decline",
    "strong": "strong",
    "weak": "weak",
    "open": "open",
    "closed": "closed",
    "win": "win",
    "lose": "lose",
    "legal": "legal",
    "illegal": "illegal",
    "hire": "hire",
    "fire": "fire",
    "owner": "owner",
    "renter": "renter",
    "has siblings": "has_siblings",
    "no siblings": "no_siblings",
    "expanding": "expanding",
    "closing": "closing",
    "true": "true",
    "false": "false",
}


ATTRIBUTE_FROM_VALUE = {
    "profit": "financial_state",
    "loss": "financial_state",
    "strong": "financial_state",
    "debt": "financial_state",
    "employed": "employment",
    "unemployed": "employment",
    "fluent": "language",
    "cannot_speak": "language",
    "no_english": "language",
    "english": "language",
    "has_siblings": "family",
    "no_siblings": "family",
    "graduated": "education",
    "no_college": "education",
    "early": "time",
    "late": "time",
    "location": "location",
    "location_past": "location",
    "owner": "ownership",
    "renter": "ownership",
    "married": "relationship",
    "single": "relationship",
    "guilty": "legal_status",
    "innocent": "legal_status",
    "alive": "health_status",
    "dead": "health_status",
    "growth": "business_growth",
    "decline": "business_growth",
    "expanding": "business_growth",
    "closing": "company_status",
    "closed": "company_status",
    "bankrupt": "company_status",
    "true": "statement_truth",
    "false": "statement_truth",
    "accept": "statement_truth",
    "reject": "statement_truth",
    "ceo": "role",
    "intern": "role",
    "engineer": "role",
}


def normalize_value(raw_value: str, sentence: str) -> str:
    sentence_text = sentence.lower()
    value_text = raw_value.lower()

    if re.search(r"\d", value_text):
        return value_text

    ordered = sorted(SEMANTIC_MAP.keys(), key=len, reverse=True)
    for phrase in ordered:
        pattern = rf"\b{re.escape(phrase)}\b"
        if re.search(pattern, value_text):
            return SEMANTIC_MAP[phrase]

    for phrase in ordered:
        pattern = rf"\b{re.escape(phrase)}\b"
        if re.search(pattern, sentence_text):
            return SEMANTIC_MAP[phrase]

    return value_text


def infer_attribute(attribute: str, normalized_value: str) -> str:
    attr = (attribute or "").strip().lower()
    if attr in {"job", "career", "employment"}:
        return "employment"
    if attr in {
        "financial_state",
        "employment",
        "language",
        "family",
        "education",
        "time",
        "location",
        "role",
        "asset",
        "relationship",
        "legal_status",
        "health_status",
        "ownership",
        "company_status",
        "business_growth",
        "statement_truth",
        "event_status",
        "logical",
    }:
        return attr

    inferred = ATTRIBUTE_FROM_VALUE.get(normalized_value)
    if inferred:
        return inferred

    return attr if attr else "unknown"


def normalize_fact(fact: Dict[str, Any]) -> Dict[str, Any]:
    normalized_value = normalize_value(str(fact.get("value", "")), str(fact.get("sentence", "")))
    semantic_attribute = infer_attribute(str(fact.get("attribute", "")), normalized_value)

    normalized = dict(fact)
    normalized["normalized_value"] = normalized_value
    normalized["attribute"] = semantic_attribute
    return normalized


def normalize_facts(facts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [normalize_fact(fact) for fact in facts]
