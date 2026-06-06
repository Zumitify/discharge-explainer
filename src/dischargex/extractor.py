"""Extract a structured CarePlan from discharge summary text via one LLM call."""

import anthropic

from .models import CarePlan

MODEL = "claude-opus-4-8"

SYSTEM_PROMPT = """\
You extract structured data from hospital discharge summaries.

Rules:
- Extract ONLY medications the patient is leaving the hospital on (discharge \
medications). Do NOT include home meds that were stopped, or meds given only \
during the hospital stay.
- Copy doses, frequencies, dates, and names exactly as written. Never guess \
or normalize a dose.
- If a field is not stated in the document, leave it null or empty. Do not \
invent follow-ups, restrictions, or warning signs.
- If the document does not look like a discharge summary, return a mostly \
empty plan with visit_reason set to "unclear - document may not be a \
discharge summary".
"""


def extract_care_plan(discharge_text: str, client: anthropic.Anthropic | None = None) -> CarePlan:
    """Run the extractor LLM call and return a validated CarePlan."""
    client = client or anthropic.Anthropic()
    response = client.messages.parse(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": discharge_text}],
        output_format=CarePlan,
    )
    return response.parsed_output
