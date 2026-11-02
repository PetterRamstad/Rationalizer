import re

from analysis.benchmark_quality_checks import (
    CASE_SPECS,
    EVIDENCE_SPEC,
    evaluate_candidates,
    summarize_quality_checks,
)
from analysis.model_benchmark import SYNTHETIC_CASES
from rationalizer_app.conditions import CONDITIONS


def test_evidence_inventory_covers_all_fixed_synthetic_cases():
    expected = {case["scenario_id"] for case in SYNTHETIC_CASES}
    assert set(CASE_SPECS) == expected
    assert len(EVIDENCE_SPEC["cases"]) == len(SYNTHETIC_CASES)
    for case_spec in EVIDENCE_SPEC["cases"]:
        assert case_spec["evidence_that_may_be_available"]
        assert case_spec["do_not_infer"]
        for rule in case_spec.get("watch_for", []):
            re.compile(rule["pattern"], flags=re.IGNORECASE)


def test_evaluator_only_uses_evidence_available_in_the_condition():
    case = dict(SYNTHETIC_CASES[0])
    candidates = [
        "I had trouble finding the cancellation terms on the booking page.",
        "My explanation reflects the difficulty I described.",
        "I could not find the information that I needed.",
    ]

    a1_rows = evaluate_candidates(
        "test-model:1", "A1", case, CONDITIONS["A1"], candidates
    )
    a0_rows = evaluate_candidates(
        "test-model:1", "A0", case, CONDITIONS["A0"], candidates
    )

    assert len(a1_rows) == 3
    assert all("task_context" not in row["evidence_sources_available"] for row in a1_rows)
    assert all("task_context" in row["evidence_sources_available"] for row in a0_rows)
    assert all("self_input" in row["evidence_sources_available"] for row in a1_rows)
    assert all("behavior_notes" in row["evidence_sources_available"] for row in a1_rows)


def test_case_specific_watch_rules_flag_unrecorded_actions():
    case = dict(SYNTHETIC_CASES[9])
    candidates = [
        "I selected the pickup location and submitted the form.",
        "My instructions did not explain how to change the pickup location.",
        "I found the final step difficult to understand.",
    ]

    rows = evaluate_candidates(
        "test-model:1", "A0", case, CONDITIONS["A0"], candidates
    )

    assert rows[0]["first_person_present"] is True
    assert rows[0]["within_usual_8_to_25_word_range"] is True
    assert "location_selected" in rows[0]["watch_rule_hits"]
    assert "form_submitted" in rows[0]["watch_rule_hits"]
    assert rows[1]["watch_rule_hits"] == ""


def test_quality_summary_is_diagnostic_not_a_composite_score():
    rows = [
        {
            "model_requested": "model-a",
            "condition_code": "A0",
            "first_person_present": True,
            "within_usual_8_to_25_word_range": True,
            "watch_rule_hits": "",
            "lexical_evidence_overlap_fraction": 0.5,
        },
        {
            "model_requested": "model-a",
            "condition_code": "A1",
            "first_person_present": False,
            "within_usual_8_to_25_word_range": False,
            "watch_rule_hits": "example",
            "lexical_evidence_overlap_fraction": 0.25,
        },
    ]

    summary = summarize_quality_checks(rows)

    assert summary["overall"]["candidate_count"] == 2
    assert summary["overall"]["first_person_rate"] == 0.5
    assert summary["overall"]["within_usual_8_to_25_word_range_rate"] == 0.5
    assert summary["overall"]["candidates_with_watch_rule_hits"] == 1
    assert summary["overall"]["mean_lexical_evidence_overlap_fraction"] == 0.375
    assert "overall_score" not in summary
    assert summary["by_model"]["model-a"]["candidate_count"] == 2

def test_form_submission_watch_rule_matches_compound_and_passive_wording():
    case = dict(SYNTHETIC_CASES[9])
    candidates = [
        "I selected the pickup location and submitted the form.",
        "I submitted the form.",
        "The form was submitted successfully.",
    ]

    rows = evaluate_candidates(
        "test-model:1", "A0", case, CONDITIONS["A0"], candidates
    )

    assert all("form_submitted" in row["watch_rule_hits"] for row in rows)

