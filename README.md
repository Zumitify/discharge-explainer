# Patient Discharge Summary Explainer

Takes a hospital discharge summary written in clinical language and produces a
plain-language version a patient can actually follow — with structured
extraction of the things they must not get wrong (medications, doses,
follow-up dates, warning signs).

## ⚠️ Disclaimers

**This is a demonstration project, not a medical device.** The output is *not*
medical advice and is not a substitute for the discharge instructions a
clinician provides. The plain-language summary is a *translation aid*,
intended to be reviewed alongside the original document. No claims of clinical
validation. Not deployed in any clinical setting.

## How it works

```
discharge text
      │
      ▼
1. Extractor (LLM)      → structured CarePlan (schema-constrained)
      ▼
2. Validator            → dose sanity bounds, drug list check (deterministic)
      ▼
3. Rewriter (LLM)       → plain-language summary, anchored to the plan
      ▼
4. Faithfulness check   → med names + numbers must trace to the plan (deterministic)
      ▼
plan.json + summary.md
```

Two LLM calls. The extractor's output is the contract that constrains the
rewriter: the summary may not mention a medication or number that doesn't
trace back to the structured plan or the original text. If the rewriter fails
the faithfulness check twice, the tool falls back to a templated summary built
directly from the plan — worse prose, but guaranteed faithful.

## Install

```bash
pip install -e ".[dev]"
export ANTHROPIC_API_KEY=your-key
```

## Usage

```bash
dischargex examples/sample_input.txt -o output/
```

Writes `output/plan.json` (the structured care plan) and `output/summary.md`
(the plain-language summary). Validation warnings are printed to stderr.

## Tests

The deterministic layers (validator, faithfulness check, templated fallback)
are unit-tested without any API calls — including planted-hallucination tests
that inject a fake medication into a summary and assert the check catches it.

```bash
pytest
```

## Scope

**In:** single discharge summary as text, English-only, CLI, two output artifacts.

**Out:** EHR integration, FHIR/HL7, multi-language, voice output,
patient-specific personalization.
