"""Validator flags implausible doses and unknown drugs without crashing."""

from dischargex.models import CarePlan, Medication
from dischargex.validator import parse_dose_mg, validate_care_plan


def _plan_with(med: Medication) -> CarePlan:
    return CarePlan(
        visit_reason="test", what_happened_brief="test",
        medications=[med], followups=[], restrictions=[], warning_signs=[],
    )


def test_parse_dose_mg():
    assert parse_dose_mg("5 mg") == 5.0
    assert parse_dose_mg("2.5mg") == 2.5
    assert parse_dose_mg("two tablets") is None


def test_normal_dose_passes(sample_plan):
    assert validate_care_plan(sample_plan) == []


def test_implausible_dose_is_flagged():
    med = Medication(name="Lisinopril", dose="500 mg", route="oral",
                     frequency="once daily", is_new=False)
    warnings = validate_care_plan(_plan_with(med))
    assert any(w.startswith("dose_warning") for w in warnings)


def test_unknown_drug_is_flagged_not_rejected():
    med = Medication(name="Fakedrugamab", dose="10 mg", route="injection",
                     frequency="monthly", is_new=True)
    warnings = validate_care_plan(_plan_with(med))
    assert any(w.startswith("unverified_medication") for w in warnings)


def test_empty_plan_flags_low_confidence():
    plan = CarePlan(visit_reason="unclear", what_happened_brief="",
                    medications=[], followups=[], restrictions=[], warning_signs=[])
    warnings = validate_care_plan(plan)
    assert any(w.startswith("low_confidence") for w in warnings)
