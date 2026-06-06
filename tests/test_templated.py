"""The templated fallback must contain every fact from the plan."""

from dischargex.templated import templated_summary


def test_all_sections_present(sample_plan):
    summary = templated_summary(sample_plan)
    for heading in [
        "## What happened",
        "## What you need to do",
        "## Your medications",
        "## Your follow-up appointments",
        "## When to call us right away",
    ]:
        assert heading in summary


def test_every_medication_appears(sample_plan):
    summary = templated_summary(sample_plan)
    for med in sample_plan.medications:
        assert med.name in summary
        assert med.dose in summary


def test_new_medication_is_called_out(sample_plan):
    summary = templated_summary(sample_plan)
    assert "new medication" in summary.lower()


def test_warning_signs_appear(sample_plan):
    summary = templated_summary(sample_plan)
    assert "fever above 101 F" in summary
