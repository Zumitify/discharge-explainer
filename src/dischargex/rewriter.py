"""Produce the plain-language summary, anchored to the validated CarePlan."""

import anthropic

from .models import CarePlan

MODEL = "claude-opus-4-8"

SYSTEM_PROMPT = """\
You rewrite hospital discharge summaries in plain language for patients, at \
roughly a 6th-grade reading level.

Output exactly these markdown sections, in this order:
## What happened
## What you need to do
## Your medications
## Your follow-up appointments
## When to call us right away

Hard rules:
- For medications, follow-ups, restrictions, and warning signs, use ONLY the \
entries in the structured care plan you are given. Never introduce a \
medication name, dose, or schedule that is not in the plan.
- Define any medical term you use in parentheses, e.g. "an anticoagulant (a \
medicine that prevents blood clots)".
- Short sentences. Active voice. Address the patient as "you".
- Do not add causal claims or advice beyond what is in the original text.
"""


def rewrite(
    discharge_text: str,
    plan: CarePlan,
    client: anthropic.Anthropic | None = None,
    extra_reminder: str | None = None,
) -> str:
    """Run the rewriter LLM call and return the plain-language markdown."""
    client = client or anthropic.Anthropic()
    user_content = (
        "Structured care plan (the only allowed source for meds, follow-ups, "
        f"and warnings):\n{plan.model_dump_json(indent=2)}\n\n"
        f"Original discharge summary (for narrative context only):\n{discharge_text}"
    )
    if extra_reminder:
        user_content += f"\n\nIMPORTANT REMINDER: {extra_reminder}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    return next(b.text for b in response.content if b.type == "text")
