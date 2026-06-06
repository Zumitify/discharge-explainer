"""CLI: discharge text in -> plan.json + summary.md out."""

import argparse
import sys
from pathlib import Path

from .extractor import extract_care_plan
from .faithfulness import check_faithfulness
from .rewriter import rewrite
from .templated import templated_summary
from .validator import validate_care_plan

DISCLAIMER = (
    "> **Disclaimer:** This is a demonstration project, not a medical device. "
    "This summary is a translation aid, not medical advice. Always follow the "
    "discharge instructions your clinician gave you.\n\n"
)

MAX_REWRITE_ATTEMPTS = 2


def run_pipeline(discharge_text: str) -> tuple[str, str, list[str]]:
    """Returns (plan_json, summary_markdown, warnings)."""
    plan = extract_care_plan(discharge_text)
    warnings = validate_care_plan(plan)

    summary = None
    for attempt in range(MAX_REWRITE_ATTEMPTS):
        reminder = None
        if attempt > 0:
            reminder = (
                "Your previous draft failed the faithfulness check. Use ONLY "
                "medications, doses, and numbers from the care plan or the original text."
            )
        candidate = rewrite(discharge_text, plan, extra_reminder=reminder)
        failures = check_faithfulness(candidate, plan, discharge_text)
        if not failures:
            summary = candidate
            break
        warnings.extend(f"rewrite_attempt_{attempt + 1}: {f}" for f in failures)

    if summary is None:
        warnings.append("fallback: rewriter failed faithfulness twice; using templated summary")
        summary = templated_summary(plan)

    return plan.model_dump_json(indent=2), DISCLAIMER + summary, warnings


def main() -> None:
    parser = argparse.ArgumentParser(description="Explain a hospital discharge summary in plain language.")
    parser.add_argument("input", type=Path, help="Path to the discharge summary text file")
    parser.add_argument("-o", "--out-dir", type=Path, default=Path("."), help="Output directory")
    args = parser.parse_args()

    discharge_text = args.input.read_text()
    plan_json, summary_md, warnings = run_pipeline(discharge_text)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "plan.json").write_text(plan_json)
    (args.out_dir / "summary.md").write_text(summary_md)

    print(f"Wrote {args.out_dir / 'plan.json'} and {args.out_dir / 'summary.md'}")
    if warnings:
        print("\nWarnings:", file=sys.stderr)
        for w in warnings:
            print(f"  - {w}", file=sys.stderr)


if __name__ == "__main__":
    main()
