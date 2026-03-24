from __future__ import annotations

import re


def split_sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"[\n\.]+", text) if part.strip()]


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()
