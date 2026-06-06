import pytest

from dischargex.models import CarePlan, Followup, Medication, Restriction, WarningSign


@pytest.fixture
def sample_plan() -> CarePlan:
    return CarePlan(
        visit_reason="chest pain",
        what_happened_brief="You had a heart attack and a stent was placed in a heart artery.",
        medications=[
            Medication(
                name="Aspirin", dose="81 mg", route="oral",
                frequency="once daily", duration=None, purpose=None, is_new=False,
            ),
            Medication(
                name="Lisinopril", dose="5 mg", route="oral",
                frequency="once daily", duration=None, purpose="for blood pressure", is_new=True,
            ),
        ],
        followups=[
            Followup(with_whom="Dr. Patel (cardiology)", when="in 2 weeks",
                     purpose=None, how_to_book="Call 555-0142"),
        ],
        restrictions=[
            Restriction(description="No heavy lifting over 10 pounds", until="1 week"),
        ],
        warning_signs=[
            WarningSign(description="fever above 101 F", action="go to the ER"),
        ],
        diet="Low-sodium diet",
        activity="May resume walking immediately",
    )
