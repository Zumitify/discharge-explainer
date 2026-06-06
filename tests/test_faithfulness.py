"""Faithfulness checks must catch planted hallucinations."""

from dischargex.faithfulness import (
    check_faithfulness,
    find_hallucinated_medications,
    find_untraceable_numbers,
)

ORIGINAL = "Aspirin 81 mg daily. Lisinopril 5 mg daily. Follow up in 2 weeks. Call 555-0142."


def test_clean_summary_passes(sample_plan):
    summary = "Take Aspirin 81 mg once daily and Lisinopril 5 mg once daily. See Dr. Patel in 2 weeks."
    assert check_faithfulness(summary, sample_plan, ORIGINAL) == []


def test_planted_fake_medication_is_caught(sample_plan):
    summary = "Take Aspirin 81 mg daily. Also take Warfarin 5 mg every evening."
    hallucinated = find_hallucinated_medications(summary, sample_plan)
    assert hallucinated == ["warfarin"]


def test_invented_number_is_caught(sample_plan):
    summary = "Take Aspirin 999 mg once daily."
    untraceable = find_untraceable_numbers(summary, sample_plan, ORIGINAL)
    assert "999" in untraceable


def test_numbers_from_original_text_are_allowed(sample_plan):
    # 555-0142 only appears in the original text, not as a plan med dose
    summary = "Call 555-0142 to book your visit with Dr. Patel."
    assert find_untraceable_numbers(summary, sample_plan, ORIGINAL) == []
