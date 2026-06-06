"""Deterministic faithfulness checks on the plain-language summary.

The summary may not mention any medication that is absent from the CarePlan,
and every number it uses must trace back to the plan or the original text.
"""

import re

from .models import CarePlan
from .validator import DOSE_BOUNDS_MG

# Med names we can recognize in free text: the bundled common-drug list.
KNOWN_MED_NAMES = set(DOSE_BOUNDS_MG)

_NUMBER_PATTERN = re.compile(r"\d+(?:\.\d+)?")


def find_hallucinated_medications(summary: str, plan: CarePlan) -> list[str]:
    """Known med names that appear in the summary but not in the plan."""
    summary_lower = summary.lower()
    plan_meds = {m.name.strip().lower() for m in plan.medications}
    return sorted(
        name for name in KNOWN_MED_NAMES
        if name in summary_lower and name not in plan_meds
    )


def find_untraceable_numbers(summary: str, plan: CarePlan, original_text: str) -> list[str]:
    """Numbers in the summary that appear in neither the plan nor the original."""
    allowed = set(_NUMBER_PATTERN.findall(plan.model_dump_json()))
    allowed |= set(_NUMBER_PATTERN.findall(original_text))
    return sorted(
        n for n in set(_NUMBER_PATTERN.findall(summary))
        if n not in allowed
    )


def check_faithfulness(summary: str, plan: CarePlan, original_text: str) -> list[str]:
    """Return a list of failure descriptions. Empty list means faithful."""
    failures: list[str] = []
    for med in find_hallucinated_medications(summary, plan):
        failures.append(f"hallucinated_medication: '{med}' is in the summary but not in the plan")
    for num in find_untraceable_numbers(summary, plan, original_text):
        failures.append(f"untraceable_number: '{num}' appears in neither the plan nor the original text")
    return failures
