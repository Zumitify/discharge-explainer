"""Templated fallback summary built directly from the CarePlan.

Worse prose than the LLM rewriter, but guaranteed faithful - every line comes
straight from the structured plan.
"""

from .models import CarePlan


def templated_summary(plan: CarePlan) -> str:
    lines: list[str] = []

    lines.append("## What happened")
    lines.append(f"You came to the hospital because of: {plan.visit_reason}.")
    lines.append(plan.what_happened_brief)
    lines.append("")

    lines.append("## What you need to do")
    if plan.restrictions:
        for r in plan.restrictions:
            until = f" (until {r.until})" if r.until else ""
            lines.append(f"- {r.description}{until}")
    if plan.diet:
        lines.append(f"- Diet: {plan.diet}")
    if plan.activity:
        lines.append(f"- Activity: {plan.activity}")
    if not (plan.restrictions or plan.diet or plan.activity):
        lines.append("- No special restrictions were listed.")
    lines.append("")

    lines.append("## Your medications")
    if plan.medications:
        for m in plan.medications:
            parts = [f"- **{m.name}** - {m.dose}, {m.route}, {m.frequency}"]
            if m.duration:
                parts.append(m.duration)
            if m.purpose:
                parts.append(f"({m.purpose})")
            if m.is_new:
                parts.append("**This is a new medication.**")
            lines.append(" ".join(parts))
    else:
        lines.append("- No discharge medications were listed.")
    lines.append("")

    lines.append("## Your follow-up appointments")
    if plan.followups:
        for f in plan.followups:
            entry = f"- {f.with_whom}: {f.when}"
            if f.purpose:
                entry += f" ({f.purpose})"
            if f.how_to_book:
                entry += f" - {f.how_to_book}"
            lines.append(entry)
    else:
        lines.append("- No follow-up appointments were listed.")
    lines.append("")

    lines.append("## When to call us right away")
    if plan.warning_signs:
        for w in plan.warning_signs:
            lines.append(f"- {w.description}: {w.action}")
    else:
        lines.append("- No specific warning signs were listed. If you feel worse, call your doctor.")

    return "\n".join(lines)
