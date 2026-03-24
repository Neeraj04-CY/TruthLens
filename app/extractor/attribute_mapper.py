from __future__ import annotations

from typing import Dict

from app.extractor.extractor import classify_attribute_by_keywords


def map_attribute_from_sentence(sentence: str, verb: str = "") -> str:
    return classify_attribute_by_keywords(sentence, verb)


def map_attributes_bulk(sentences: list[str]) -> Dict[str, str]:
    return {sentence: classify_attribute_by_keywords(sentence) for sentence in sentences}
