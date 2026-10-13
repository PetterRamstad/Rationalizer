import pandas as pd

from analysis.analysis_template import condition_descriptives, validate_sessions


def synthetic_responses(participants=10):
    rows = []
    conditions = ["A0", "A1", "A2", "A3", "A4"]
    for person in range(participants):
        for position, condition in enumerate(conditions):
            item_index = (position + person) % 5
            selected = ["candidate"] if (person + position) % 3 == 0 else []
            final_text = "A synthetic explanation." if (person + position) % 2 == 0 else ""
            rows.append({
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
            })
    return pd.DataFrame(rows)


def test_validates_five_trial_sessions_and_summarizes_participation():
    responses = synthetic_responses()
    assert validate_sessions(responses) == []
    summary = condition_descriptives(responses)
    assert len(summary) == 5
    assert list(summary["condition_code"]) == ["A0", "A1", "A2", "A3", "A4"]
    assert "participation_rate" in summary.columns
    assert summary["n_trials"].tolist() == [10, 10, 10, 10, 10]


def test_validation_flags_missing_trial():
    responses = synthetic_responses()
    responses = responses.drop(responses.index[0])
    issues = validate_sessions(responses)
    assert any("expected 5 response rows" in issue for issue in issues)
