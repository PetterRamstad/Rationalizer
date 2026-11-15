import pandas as pd

from analysis.analysis_template import (
    condition_descriptives,
    derive_participation,
    fit_primary_gee,
    paired_mcnemar_comparisons,
    response_table,
    validate_sessions,
)


def synthetic_responses(participants=12):
    import numpy as np

    rng = np.random.default_rng(4200 + participants)
    rows = []
    conditions = ["A0", "A1", "A2", "A3", "A4"]
    for person in range(participants):
        for condition_index, condition in enumerate(conditions):
            # Rotate order/item mapping so condition is not perfectly aliased with position.
            position = (condition_index + person) % 5
            item_index = (position + person) % 5
            selected = ["candidate"] if rng.random() < 0.35 else []
            final_text = "Synthetic explanation." if rng.random() < 0.45 else ""
            rows.append(
                {
                    "participant_code": f"SYNTH-{person:03d}",
                    "condition_code": condition,
                    "item_id": f"Q{item_index + 1}",
                    "trial_position": position,
                    "rationale_participation": bool(final_text or selected),
                    "pre_display_text": final_text,
                    "final_text": final_text,
                    "selected_rationales": selected,
                    "generation_ms": 500 + position * 10,
                    "elapsed_ms": 18000 + person,
                    "task_duration_ms": 4000 + position * 100,
                    "reflection_wait_ms": 15000,
                    "outcome_ratings.agency": 4 + (person + position) % 4,
                    "outcome_ratings.authenticity": 3 + (person + position) % 5,
                    "outcome_ratings.helpfulness": 4 + (person + position) % 4,
                    "outcome_ratings.influence": 2 + (person + position) % 5,
                    "outcome_ratings.effort": 3 + (person + position) % 4,
                }
            )
    return pd.DataFrame(rows)


def test_validates_five_trial_sessions_and_summarizes_four_patterns():
    responses = synthetic_responses()
    assert validate_sessions(responses) == []
    summary = condition_descriptives(responses)
    assert len(summary) == 5
    assert list(summary["condition_code"]) == ["A0", "A1", "A2", "A3", "A4"]
    for column in (
        "participation_rate",
        "self_text_only_rate",
        "suggestions_only_rate",
        "both_rate",
        "neither_rate",
    ):
        assert column in summary.columns
    assert summary["n_trials"].tolist() == [12, 12, 12, 12, 12]


def test_primary_outcome_derived_from_raw_text_or_selection_and_flags_mismatch():
    responses = synthetic_responses(participants=1)
    responses.loc[responses.index[0], "rationale_participation"] = False
    responses.loc[responses.index[0], "final_text"] = "Actually submitted"
    derived = derive_participation(responses)
    assert bool(derived.iloc[0]["rationale_participation_derived"]) is True
    assert bool(derived.iloc[0]["stored_primary_outcome_mismatch"]) is True


def test_patterns_distinguish_text_only_suggestions_only_both_neither():
    source = pd.DataFrame(
        [
            {"final_text": "text", "selected_rationales": []},
            {"final_text": "", "selected_rationales": ["x"]},
            {"final_text": "text", "selected_rationales": ["x"]},
            {"final_text": "", "selected_rationales": []},
        ]
    )
    result = derive_participation(source)
    assert result["participation_pattern_derived"].tolist() == [
        "self_text_only",
        "suggestions_only",
        "both",
        "neither",
    ]
    assert result["rationale_participation_derived"].tolist() == [
        True,
        True,
        True,
        False,
    ]


def test_validation_flags_missing_trial():
    responses = synthetic_responses()
    issues = validate_sessions(responses.drop(responses.index[0]))
    assert any("expected 5 response rows" in issue for issue in issues)


def test_paired_comparisons_use_same_complete_sessions_and_holm_adjustment():
    result, n_complete = paired_mcnemar_comparisons(
        synthetic_responses(), bootstrap_reps=200, seed=7
    )
    assert n_complete == 12
    assert list(result["ablation_condition"]) == ["A1", "A2", "A3", "A4"]
    assert result["p_holm_adjusted"].between(0, 1).all()
    assert result["risk_difference_bootstrap_ci_low"].notna().all()


def test_response_event_ingestion_rederives_primary_outcome():
    events = pd.DataFrame(
        [
            {
                "event_id": 1,
                "timestamp_utc": "2026-01-01T00:00:00Z",
                "participant_code": "SYNTH-CSV-01",
                "condition_code": "A0",
                "item_id": "Q1",
                "event_type": "response",
                "payload": {
                    "final_text": "Written by test",
                    "selected_rationales": [],
                    "rationale_participation": False,
                    "trial_position": 0,
                },
            }
        ]
    )
    result = response_table(events)
    assert bool(result.iloc[0]["rationale_participation_derived"]) is True
    assert bool(result.iloc[0]["stored_primary_outcome_mismatch"]) is True
    assert result.iloc[0]["participation_pattern_derived"] == "self_text_only"


def test_candidate_gee_fits_synthetic_five_trial_sessions_and_returns_four_contrasts():
    fitted, contrasts, n_complete = fit_primary_gee(
        synthetic_responses(participants=60)
    )
    assert n_complete == 60
    assert len(contrasts) == 4
    assert set(contrasts["ablation_condition"]) == {"A1", "A2", "A3", "A4"}
    assert contrasts["odds_ratio_ablation_vs_a0"].notna().all()


def test_report_result_template_is_valid_csv_with_fixed_column_count():
    import csv
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "study" / "result_table_templates.csv"
    with path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        header = reader.fieldnames
        rows = list(reader)
    assert header is not None
    assert len(header) == 10
    assert len(rows) >= 5
    assert all(len(row) == len(header) for row in rows)


def test_response_table_uses_latest_revision_but_preserves_raw_event_history():

    events = pd.DataFrame(
        [
            {
                "event_id": 20,
                "timestamp_utc": "2026-10-15T09:00:00+00:00",
                "participant_code": "SYNTH-REVISION-ANALYSIS",
                "condition_code": "A0",
                "item_id": "Q1",
                "event_type": "response",
                "payload": {
                    "participant_code": "SYNTH-REVISION-ANALYSIS",
                    "condition": "A0",
                    "item_id": "Q1",
                    "item_text": "Synthetic item",
                    "rating": 2,
                    "final_text": "Original",
                    "pre_display_text": "",
                    "selected_rationales": [],
                    "not_selected_rationales": ["Candidate"],
                    "outcome_ratings": {},
                    "trial_position": 0,
                    "rationale_participation": True,
                },
            },
            {
                "event_id": 25,
                "timestamp_utc": "2026-10-15T09:05:00+00:00",
                "participant_code": "SYNTH-REVISION-ANALYSIS",
                "condition_code": "A0",
                "item_id": "Q1",
                "event_type": "response_revision",
                "payload": {
                    "participant_code": "SYNTH-REVISION-ANALYSIS",
                    "condition": "A0",
                    "item_id": "Q1",
                    "item_text": "Synthetic item",
                    "rating": 6,
                    "final_text": "Corrected",
                    "pre_display_text": "",
                    "selected_rationales": ["Candidate"],
                    "not_selected_rationales": [],
                    "outcome_ratings": {},
                    "trial_position": 0,
                    "rationale_participation": True,
                    "revision_number": 1,
                    "supersedes_event_id": 20,
                },
            },
        ]
    )
    responses = response_table(events)
    assert len(responses) == 1
    assert responses.iloc[0]["event_id"] == 25
    assert responses.iloc[0]["event_type"] == "response_revision"
    assert responses.iloc[0]["rating"] == 6
    assert responses.iloc[0]["final_text"] == "Corrected"



def test_demo_results_data_is_explicitly_synthetic_and_has_five_conditions():
    from analysis.results_report import simulate_demo

    responses = simulate_demo(n=8, seed=17)
    assert len(responses) == 40
    assert responses["participant_code"].str.startswith("DEMO-SYNTH-").all()
    assert set(responses["condition_code"]) == {"A0", "A1", "A2", "A3", "A4"}
    assert responses.groupby("participant_code")["condition_code"].nunique().eq(5).all()


def test_demo_report_has_prominent_synthetic_warning():
    from analysis.results_report import make_report, simulate_demo

    responses = simulate_demo(n=12, seed=18)
    report = make_report(responses, "demo", [])
    assert "SYNTHETIC DEMONSTRATION ONLY" in report
    assert "fabricated" in report
    assert "Primary outcome" in report
    assert "Friedman" in report


def test_firth_matches_closed_form_and_handles_separation():
    """Firth estimate for one binary predictor equals the log odds ratio with 0.5 added per cell."""
    import numpy as np
    from analysis.analysis_template import _firth_fit, gee_is_usable

    y = np.array([1] * 9 + [1] * 8 + [0])  # 9/9 vs 8/9: ordinary ML diverges
    group = np.array([0] * 9 + [1] * 9)
    X = np.column_stack([np.ones(18), group])
    beta, full = _firth_fit(X, y)
    assert np.isclose(beta[1], np.log((8.5 / 1.5) / (9.5 / 0.5)), atol=1e-6)
    _, reduced = _firth_fit(X, y, fixed_zero=1)
    assert full >= reduced
    assert not gee_is_usable(pd.DataFrame({"log_odds_difference_ablation_minus_a0": [48.2, -1.0]}))[0]
    assert gee_is_usable(pd.DataFrame({"log_odds_difference_ablation_minus_a0": [0.4, -1.0]}))[0]


def _synthetic_generation_events():
    """Fictional generation events whose hashes come from each frozen prompt version."""
    import hashlib
    import json

    from analysis.analysis_template import build_prompt_version
    from rationalizer_app.conditions import get_condition
    from rationalizer_app.schemas import GenerateRequest

    def event(code, condition, version, sha_override=None, context=False):
        payload = {
            "rating": 5,
            "item_text": "Synthetic item text.",
            "context_supplied_to_prompt": context,
            "behavior_notes_text_to_model": "Synthetic behaviour note.",
            "self_input_to_model": "Synthetic own words.",
        }
        req = GenerateRequest(
            participant_code=code,
            condition=condition,
            item_id="Q1",
            item_text=payload["item_text"],
            rating=payload["rating"],
            behavior_notes=payload["behavior_notes_text_to_model"],
            self_input=payload["self_input_to_model"],
        )
        prompt = build_prompt_version(req, get_condition(condition), version)
        payload["prompt_sha256"] = sha_override or hashlib.sha256(
            prompt.encode("utf-8")
        ).hexdigest()
        return {
            "participant_code": code,
            "condition_code": condition,
            "item_id": "Q1",
            "event_type": "generation",
            "payload_json": json.dumps(payload),
        }

    rows = [
        event("SYNTH-V1", "A1", "v1"),
        event("SYNTH-V1", "A4", "v1"),
        event("SYNTH-V2", "A1", "v2"),
        event("SYNTH-UNK", "A1", "v1", sha_override="0" * 64),
        event("SYNTH-MIX", "A1", "v1"),
        event("SYNTH-MIX", "A4", "v2"),
        # Context-supplied prompts cannot be rebuilt and must be skipped.
        event("SYNTH-CTX", "A0", "v2", context=True),
    ]
    return pd.DataFrame(rows)


def test_prompt_versions_differ_only_in_grounding_sentence():
    from analysis.analysis_template import (
        PROMPT_V1_GROUNDING,
        PROMPT_V2_GROUNDING,
        build_prompt_version,
    )
    from rationalizer_app.conditions import get_condition
    from rationalizer_app.schemas import GenerateRequest

    req = GenerateRequest(
        participant_code="SYNTH-X", condition="A1", item_id="Q1",
        item_text="Synthetic item.", rating=3,
    )
    v1 = build_prompt_version(req, get_condition("A1"), "v1")
    v2 = build_prompt_version(req, get_condition("A1"), "v2")
    assert v1 != v2
    assert PROMPT_V1_GROUNDING in v1 and PROMPT_V2_GROUNDING not in v1
    assert v1.replace(PROMPT_V1_GROUNDING, PROMPT_V2_GROUNDING) == v2


def test_detect_prompt_versions_synthetic():
    from analysis.analysis_template import detect_prompt_versions

    result = detect_prompt_versions(_synthetic_generation_events()).set_index(
        "participant_code"
    )
    assert result.loc["SYNTH-V1"].tolist() == ["v1", 2, 2]
    assert result.loc["SYNTH-V2"].tolist() == ["v2", 1, 1]
    assert result.loc["SYNTH-UNK"].tolist() == ["unknown", 0, 1]
    assert result.loc["SYNTH-MIX"].tolist() == ["mixed", 2, 2]
    assert result.loc["SYNTH-CTX"].tolist() == ["unknown", 0, 0]


def test_detect_prompt_versions_requires_generation_events():
    import pytest

    from analysis.analysis_template import detect_prompt_versions

    events = pd.DataFrame(
        [{"participant_code": "SYNTH-1", "condition_code": "A1", "item_id": "Q1",
          "event_type": "response", "payload_json": "{}"}]
    )
    with pytest.raises(ValueError):
        detect_prompt_versions(events)
