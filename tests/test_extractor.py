from app.extractor.extractor import extract_facts


def test_extracts_multiple_facts_from_sample():
    text = "\n".join(
        [
            "Arjun cannot speak English in interview records.",
            "Arjun is fluent in English during formal communication.",
            "Arjun has no siblings in affidavit records.",
            "Arjun has a younger brother in testimony records.",
        ]
    )
    facts = extract_facts(text, source_document="sample.txt")

    assert len(facts) >= 4
    attributes = {fact["attribute"] for fact in facts}
    assert "language" in attributes
    assert "family" in attributes
