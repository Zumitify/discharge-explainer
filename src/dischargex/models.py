"""Pydantic schema for the structured care plan.

The CarePlan is the trusted artifact: the extractor fills it, the validator
checks it, and the rewriter is only allowed to use facts that appear in it.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Medication(BaseModel):
    name: str
    dose: str = Field(description='e.g. "5 mg"')
    route: Literal["oral", "topical", "injection", "inhaled", "other"]
    frequency: str = Field(description='e.g. "twice daily"')
    duration: Optional[str] = Field(default=None, description='e.g. "for 7 days", null if ongoing')
    purpose: Optional[str] = Field(default=None, description='e.g. "for blood pressure"')
    is_new: bool = Field(description="True if introduced this admission")


class Followup(BaseModel):
    with_whom: str = Field(description='e.g. "Dr. Patel (cardiology)"')
    when: str = Field(description="Raw text from the summary")
    purpose: Optional[str] = None
    how_to_book: Optional[str] = None


class WarningSign(BaseModel):
    description: str = Field(description='e.g. "fever above 101°F"')
    action: str = Field(description='e.g. "call the office" or "go to the ER"')


class Restriction(BaseModel):
    description: str
    until: Optional[str] = None


class CarePlan(BaseModel):
    visit_reason: str
    what_happened_brief: str
    medications: list[Medication]
    followups: list[Followup]
    restrictions: list[Restriction]
    warning_signs: list[WarningSign]
    diet: Optional[str] = None
    activity: Optional[str] = None
