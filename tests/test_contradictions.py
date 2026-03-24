from app.api.routes import run_full_pipeline


def test_detects_language_and_family_conflicts():
    text = "\n".join(
        [
            "Arjun cannot speak English in official interview records today.",
            "Arjun is fluent in English during formal communication today.",
            "Arjun has no siblings according to sworn affidavit records.",
            "Arjun has a younger brother in verified family testimony records.",
        ]
    )

    result = run_full_pipeline(text)
    summary = {item["type"] for item in result.get("conflict_types_summary", [])}

    assert result["metrics"]["contradictions"] > 0
    assert "language_conflict" in summary
    assert "family_conflict" in summary
