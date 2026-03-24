from app.api.routes import run_full_pipeline


def test_reliability_decreases_with_conflicts():
    clean_text = "Rahul works as an engineer in Bengaluru with consistent records."
    conflicting_text = "\n".join(
        [
            "Rahul is employed with payroll records.",
            "Rahul is unemployed in another statement.",
            "Rahul cannot speak English in interview records.",
            "Rahul is fluent in English in meeting transcripts.",
        ]
    )

    clean_result = run_full_pipeline(clean_text)
    conflict_result = run_full_pipeline(conflicting_text)

    assert clean_result["reliability_score"] >= conflict_result["reliability_score"]
