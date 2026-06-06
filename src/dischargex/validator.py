"""Deterministic post-extraction checks. Failures become warnings, not errors."""

import re

from .models import CarePlan

# Sanity upper bounds (mg per single dose) for a few common outpatient meds.
# Deliberately small - this is a demo, not a clinical reference.
DOSE_BOUNDS_MG: dict[str, float] = {
    "lisinopril": 80,
    "metoprolol": 400,
    "atorvastatin": 80,
    "amlodipine": 10,
    "metformin": 2000,
    "warfarin": 15,
    "apixaban": 10,
    "furosemide": 600,
    "amoxicillin": 1000,
    "ibuprofen": 800,
    "acetaminophen": 1000,
    "aspirin": 650,
    "omeprazole": 40,
    "gabapentin": 1200,
    "prednisone": 80,
}

_MG_PATTERN = re.compile(r"([\d.]+)\s*mg\b", re.IGNORECASE)


def parse_dose_mg(dose: str) -> float | None:
    """Pull a milligram value out of a dose string like '5 mg' or '2.5mg'."""
    match = _MG_PATTERN.search(dose)
    if not match:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def validate_care_plan(plan: CarePlan) -> list[str]:
    """Return a list of human-readable warnings. Empty list means clean."""
    warnings: list[str] = []

    for med in plan.medications:
        name_key = med.name.strip().lower()
        dose_mg = parse_dose_mg(med.dose)

        if dose_mg is None:
            warnings.append(f"dose_unparsed: could not parse a mg value from '{med.dose}' for {med.name}")
            continue

        bound = DOSE_BOUNDS_MG.get(name_key)
        if bound is None:
            warnings.append(f"unverified_medication: '{med.name}' not in the bundled drug list")
        elif dose_mg > bound:
            warnings.append(
                f"dose_warning: {med.name} {med.dose} exceeds sanity bound of {bound:g} mg"
            )

    if not plan.medications and not plan.followups and not plan.warning_signs:
        warnings.append("low_confidence: plan is mostly empty - input may not be a discharge summary")

    return warnings
