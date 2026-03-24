import re
from typing import Dict, List, Optional
from app.normalizer.semantic_normalizer import infer_attribute, normalize_value


NEGATION_MARKERS = (
    " no ",
    " not ",
    " never ",
    " none ",
    " cannot ",
    " can't ",
    " didn't ",
    " won't ",
    " without ",
    " denied ",
    " deny ",
)
PRONOUNS = {"he", "she", "him", "her"}
ATTRIBUTE_UNKNOWN = "unknown"
VERB_MARKERS = {
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "has",
    "have",
    "had",
    "do",
    "does",
    "did",
    "works",
    "worked",
    "work",
    "lives",
    "live",
    "lived",
    "left",
    "leave",
    "promised",
    "promise",
    "accepted",
    "accept",
    "rejected",
    "reject",
    "speak",
    "speaks",
    "can",
    "cannot",
}


ONTOLOGY_ATTRIBUTES = {
    "financial_state",
    "employment",
    "language",
    "family",
    "education",
    "location",
    "time",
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
}


LANGUAGE_KEYWORDS = ["speak", "language", "fluent", "english", "cannot speak", "can speak"]
FAMILY_KEYWORDS = ["brother", "sister", "siblings", "family"]
EMPLOYMENT_KEYWORDS = ["job", "work", "employed", "unemployed", "engineer", "experience", "career", "occupation"]
LOCATION_KEYWORDS = ["live", "lives", "worked in", "stay", "hometown", "moved to", "in "]
FINANCIAL_KEYWORDS = ["profit", "loss", "debt", "bankrupt", "financial", "revenue", "income"]


ATTRIBUTE_ONTOLOGY_MAP: Dict[str, List[str]] = {
    "language": ["speak", "speaks", "fluent", "language", "cannot speak", "can speak"],
    "employment": ["job", "work", "employed", "unemployed", "profession", "occupation", "experience", "career", "role"],
    "family": ["brother", "sister", "siblings", "family"],
    "location": ["lives", "live", "lived", "stay", "stayed", "work in", "worked in", "moved to", "hometown"],
    "financial_state": ["profit", "loss", "debt", "bankrupt", "financially strong", "financially weak", "revenue", "income"],
}


NOISE_PATTERNS = [
    re.compile(r'^\s*".*"\s*$'),
    re.compile(r"^\s*'.*'\s*$"),
    re.compile(r"\b(journal|vol\.|doi|reference|citation)\b", re.IGNORECASE),
    re.compile(r"\b(definition|defined as|means that|philosophy|truth is|in general)\b", re.IGNORECASE),
    re.compile(r"\b(author bio|biography|about the author|editorial board)\b", re.IGNORECASE),
]


ATTRIBUTE_RULES = {
    "language": [
        ("cannot speak english", "cannot_speak"),
        ("can not speak english", "cannot_speak"),
        ("can't speak english", "cannot_speak"),
        ("fluent in english", "fluent"),
        ("fluent english", "fluent"),
        ("speaks english", "fluent"),
    ],
    "family": [
        ("no siblings", "no_siblings"),
        ("no sibling", "no_siblings"),
        ("only child", "no_siblings"),
        ("has a younger brother", "has_siblings"),
        ("has younger brother", "has_siblings"),
        ("has a younger sister", "has_siblings"),
        ("has younger sister", "has_siblings"),
        ("has a brother", "has_siblings"),
        ("has a sister", "has_siblings"),
        ("siblings", "has_siblings"),
    ],
    "employment": [
        ("unemployed", "unemployed"),
        ("jobless", "unemployed"),
        ("hired", "employed"),
        ("fired", "unemployed"),
        ("software engineer", "employed"),
        ("engineer", "employed"),
        ("worked", "employed"),
        ("experience", "employed"),
        ("employed", "employed"),
    ],
    "financial_state": [
        ("profit", "profit"),
        ("loss", "loss"),
        ("debt", "debt"),
        ("bankrupt", "bankrupt"),
        ("revenue", "revenue"),
        ("profitable", "profit"),
    ],
    "role": [
        ("ceo", "ceo"),
        ("intern", "intern"),
        ("engineer", "engineer"),
        ("manager", "manager"),
        ("director", "director"),
    ],
    "relationship": [
        ("married", "married"),
        ("single", "single"),
        ("divorced", "divorced"),
    ],
    "education": [
        ("never attended college", "not_attended"),
        ("did not attend college", "not_attended"),
        ("no college", "not_attended"),
        ("graduated college", "graduated"),
        ("graduated from college", "graduated"),
        ("college graduate", "graduated"),
    ],
    "ownership": [
        ("no car", "no_car"),
        ("does not own a car", "no_car"),
        ("doesn't own a car", "no_car"),
        ("drives a car", "drives_car"),
        ("owns a car", "drives_car"),
        ("drives car", "drives_car"),
        ("owner", "owner"),
        ("renter", "renter"),
        ("owns", "owns"),
        ("does not own", "not_owns"),
    ],
    "legal_status": [
        ("guilty", "guilty"),
        ("innocent", "innocent"),
        ("legal", "legal"),
        ("illegal", "illegal"),
    ],
    "health_status": [
        ("alive", "alive"),
        ("dead", "dead"),
        ("critical", "critical"),
    ],
    "company_status": [
        ("closed", "closed"),
        ("shutdown", "closed"),
        ("bankrupt", "bankrupt"),
    ],
    "business_growth": [
        ("growing", "growth"),
        ("expanding", "expanding"),
        ("decline", "decline"),
        ("decrease", "decline"),
        ("increase", "increase"),
    ],
    "statement_truth": [
        ("true", "true"),
        ("false", "false"),
        ("accept", "accept"),
        ("reject", "reject"),
    ],
    "event_status": [
        ("open", "open"),
        ("closed", "closed"),
        ("success", "success"),
        ("failure", "failure"),
    ],
}


def extract_facts(text: str, source_document: Optional[str] = None) -> List[Dict[str, Optional[str]]]:
    """Extract structured facts for deterministic attribute comparison."""
    sentences = _split_sentences(text)
    facts: List[Dict[str, Optional[str]]] = []
    last_subject = ""

    for sentence in sentences:
        subject = _extract_subject(sentence, last_subject)
        if subject and subject not in PRONOUNS:
            last_subject = subject

        lowered = sentence.lower()
        polarity = "negative" if _is_negative(lowered) else "positive"
        attribute, value = _map_attribute_value(lowered)
        time = _extract_time(lowered)

        if attribute == "location" and not value:
            value = _extract_location(lowered)

        if attribute == "wake_time" and not value:
            value = time

        if not value:
            value = _fallback_value(lowered)

        normalized_value = normalize_value(str(value), lowered)
        semantic_attribute = infer_attribute(attribute, normalized_value)
        canonical_attribute = _normalize_attribute_with_ontology(lowered, semantic_attribute)
        negated = _is_negative(lowered)

        candidate_fact: Dict[str, Optional[str]] = {
            "subject": subject,
            "attribute": canonical_attribute,
            "value": value,
            "normalized_value": normalized_value,
            "time": time,
            "polarity": polarity,
            "negated": negated,
            "sentence": sentence,
            "source_document": source_document,
        }

        if is_valid_fact(sentence, subject, canonical_attribute, str(value or "")):
            facts.append(candidate_fact)
            continue

        fallback_fact = _build_fallback_fact(sentence, last_subject, source_document)
        if fallback_fact:
            fallback_subject = str(fallback_fact.get("subject") or "")
            if fallback_subject and fallback_subject not in PRONOUNS:
                last_subject = fallback_subject
            facts.append(fallback_fact)

    return facts


def _split_sentences(text: str) -> List[str]:
    chunks = [part.strip() for part in re.split(r"[\n\.]+", text) if part.strip()]
    return chunks


def _extract_subject(sentence: str, last_subject: str) -> str:
    tokens = sentence.strip().split()
    if not tokens:
        return ""

    subject = tokens[0].strip(" ,")
    if subject.endswith("'s"):
        subject = subject[:-2]
    if subject.endswith("s") and "'" in tokens[0]:
        subject = subject.rstrip("s")
    lowered = subject.lower()
    if lowered in PRONOUNS:
        return last_subject.lower() if last_subject else lowered
    if lowered in {"the", "a", "an", "this", "that", "these", "those"} and len(tokens) > 1:
        candidate = tokens[1].strip(" ,").lower()
        if candidate not in {"company", "organization", "suspect", "person"}:
            return candidate
    return lowered


def _extract_action(sentence: str) -> str:
    for marker in (" was ", " attended ", " went ", " denied ", " claimed "):
        if marker in f" {sentence} ":
            return marker.strip()
    return "reported"


def _map_attribute_value(sentence: str) -> tuple[str, Optional[str]]:
    if re.search(r"\balthough\b|\bdespite\b", sentence) or " but " in f" {sentence} ":
        return "statement_truth", "concessive_conflict"

    if "never left" in sentence and "hometown" in sentence:
        return "location", "hometown"

    location_value = _extract_location(sentence)
    location_markers = [" worked in ", " work in ", " moved to ", " lived in ", " live in ", " stayed in ", " stay in "]
    if location_value and any(marker in f" {sentence} " for marker in location_markers):
        return "location", location_value

    if "born" in sentence:
        birth = re.search(r"\bborn\s+(\d{4})\b", sentence)
        if birth:
            return "time", f"{birth.group(1)}_birth"

    age = re.search(r"\b(\d{1,3})\s*(years old|year old|yrs old|yr old)\b", sentence)
    if age:
        return "time", age.group(1)

    wake_value = _extract_wake_value(sentence)
    if wake_value:
        return "time", wake_value

    for attribute, rules in ATTRIBUTE_RULES.items():
        for marker, mapped_value in rules:
            if marker in sentence:
                return attribute, mapped_value

    location_markers = [" was in ", " lived in ", " live in ", " stayed in ", " moved to ", " worked in ", " work in "]
    if location_value and any(marker in f" {sentence} " for marker in location_markers):
        return "location", location_value

    return ATTRIBUTE_UNKNOWN, None


def _extract_location(sentence: str) -> Optional[str]:
    for known in ["mumbai", "delhi", "bangalore", "singapore", "london", "new york"]:
        if re.search(rf"\b{re.escape(known)}\b", sentence):
            return known

    match = re.search(r"\bin\s+([a-zA-Z]+)", sentence)
    if match:
        return match.group(1).lower()

    office_patterns = ("office",)
    for item in office_patterns:
        if item in sentence:
            return item
    return None


def _extract_date(sentence: str) -> Optional[str]:
    match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", sentence)
    return match.group(0) if match else None


def _extract_time(sentence: str) -> Optional[str]:
    clock = re.search(r"\b\d{1,2}\s*(am|pm)\b", sentence)
    if clock:
        return clock.group(0).lower().replace("  ", " ").strip()

    iso_date = _extract_date(sentence)
    if iso_date:
        return iso_date

    if "morning" in sentence:
        return "morning"
    if "afternoon" in sentence:
        return "afternoon"
    if "evening" in sentence:
        return "evening"

    week = re.search(r"\b(first|second|third|last)\s+week\s+of\s+([a-zA-Z]+)\b", sentence)
    if week:
        return f"{week.group(1).lower()} week of {week.group(2).lower()}"

    return None


def _is_negative(sentence: str) -> bool:
    wrapped = f" {sentence} "
    return any(marker in wrapped for marker in NEGATION_MARKERS)


def _extract_wake_value(sentence: str) -> Optional[str]:
    clock = re.search(r"\b(\d{1,2})\s*(am|pm)\b", sentence)
    if "wake" in sentence and clock:
        return f"{clock.group(1)}{clock.group(2).lower()}"
    if "wake" in sentence and "afternoon" in sentence:
        return "afternoon"
    if "wake" in sentence and "morning" in sentence:
        return "morning"
    return None


def _fallback_value(sentence: str) -> str:
    words = [token for token in re.findall(r"[a-zA-Z0-9_]+", sentence) if token]
    if not words:
        return "reported"
    return "_".join(words[:4]).lower()


def is_valid_fact(sentence: str, subject: str, attribute: str, value: str) -> bool:
    sentence_text = str(sentence or "").strip()
    subject_text = str(subject or "").strip().lower()
    attribute_text = str(attribute or "").strip().lower()
    value_text = str(value or "").strip().lower()

    if not sentence_text or not subject_text or not attribute_text or not value_text:
        return False

    if attribute_text in {"unspecified", "unknown", ATTRIBUTE_UNKNOWN}:
        return False

    if attribute_text not in ONTOLOGY_ATTRIBUTES:
        return False

    if len(re.findall(r"\b\w+\b", sentence_text)) <= 6:
        return False

    if _is_noise_sentence(sentence_text):
        return False

    if subject_text in PRONOUNS or subject_text in {"it", "they", "we", "i"}:
        return False

    return _contains_verb(sentence_text)


def _contains_verb(sentence: str) -> bool:
    lowered = sentence.lower()
    tokens = re.findall(r"[a-zA-Z']+", lowered)

    if any(token in VERB_MARKERS for token in tokens):
        return True

    return any(token.endswith("ed") or token.endswith("ing") for token in tokens)


def _is_noise_sentence(sentence: str) -> bool:
    stripped = sentence.strip()
    if len(stripped.split()) <= 1:
        return True

    if ":" in stripped and len(stripped.split()) <= 5:
        return True

    for pattern in NOISE_PATTERNS:
        if pattern.search(stripped):
            return True

    return False


def _build_fallback_fact(sentence: str, last_subject: str, source_document: Optional[str]) -> Optional[Dict[str, Optional[str]]]:
    sentence_text = str(sentence or "").strip()
    if not sentence_text:
        return None

    lowered = sentence_text.lower()
    subject = _extract_subject_from_fallback(sentence_text, last_subject)
    verb = _extract_fallback_verb(sentence_text)
    value = _extract_value_from_verb(sentence_text, verb)
    attribute = classify_attribute_by_keywords(lowered, verb)

    if not subject:
        return None
    if not attribute:
        attribute = "statement_truth"
    if not value:
        value = _fallback_value(lowered).replace("_", " ")

    normalized_value = normalize_value(str(value), lowered)
    canonical_attribute = _normalize_attribute_with_ontology(lowered, infer_attribute(attribute, normalized_value))

    return {
        "subject": subject,
        "attribute": canonical_attribute,
        "value": value,
        "normalized_value": normalized_value,
        "time": _extract_time(lowered),
        "polarity": "negative" if _is_negative(lowered) else "positive",
        "negated": _is_negative(lowered),
        "sentence": sentence_text,
        "source_document": source_document,
    }


def classify_attribute_by_keywords(sentence: str, verb: str = "") -> str:
    text = f" {sentence.lower()} "
    if any(keyword in text for keyword in [f" {k} " for k in LANGUAGE_KEYWORDS]):
        return "language"
    if any(keyword in text for keyword in [f" {k} " for k in FAMILY_KEYWORDS]):
        return "family"
    if any(keyword in text for keyword in [f" {k} " for k in FINANCIAL_KEYWORDS]):
        return "financial_state"
    if any(keyword in text for keyword in [f" {k} " for k in EMPLOYMENT_KEYWORDS]):
        return "employment"
    if any(keyword in sentence.lower() for keyword in LOCATION_KEYWORDS):
        return "location"

    if verb in {"speak", "speaks"}:
        return "language"
    if verb in {"live", "lives", "lived", "moved", "stay", "stayed"}:
        return "location"
    if verb in {"worked", "work", "works", "employed"}:
        return "employment"
    return "statement_truth"


def _extract_subject_from_fallback(sentence: str, last_subject: str) -> str:
    tokens = re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
    for token in tokens[:4]:
        lowered = token.lower()
        if lowered in PRONOUNS:
            continue
        if lowered in {"the", "a", "an", "this", "that", "these", "those"}:
            continue
        return lowered
    return last_subject.lower() if last_subject else ""


def _extract_fallback_verb(sentence: str) -> str:
    tokens = re.findall(r"[a-zA-Z']+", sentence.lower())
    for token in tokens:
        if token in VERB_MARKERS:
            return token
    for token in tokens:
        if token.endswith("ed") or token.endswith("ing"):
            return token
    return ""


def _extract_value_from_verb(sentence: str, verb: str) -> str:
    if not verb:
        return sentence.strip()
    lowered = sentence.lower()
    idx = lowered.find(verb)
    if idx < 0:
        return sentence.strip()
    return sentence[idx:].strip()


def _normalize_attribute_with_ontology(sentence: str, attribute: str) -> str:
    attr = str(attribute or "").strip().lower()
    if attr in ATTRIBUTE_ONTOLOGY_MAP or attr in ONTOLOGY_ATTRIBUTES:
        return attr

    text = f" {sentence.lower()} "
    for canonical, aliases in ATTRIBUTE_ONTOLOGY_MAP.items():
        for alias in aliases:
            if f" {alias} " in text:
                return canonical

    return attr
