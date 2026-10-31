from analysis.synthetic_simulation.personas import generate_personas
from analysis.synthetic_simulation.runner import (
    CONDITIONS, EXPERIENCE_ITEMS, run_simulation, validate_config, validate_response,
)
import json
import pytest


def _config():
    return {"items": [
        {"id": f"Q{i}", "prompt": f"Task rating {i}.", "task_instruction": f"Do fictional task {i}.",
         "context": f"Fictional task context {i}.", "behavior_summary": f"Fictional action summary {i}.",
         "rationale_options": [{"id": f"Q{i}-R{j}", "text": f"Option {j}"} for j in range(1, 4)]}
        for i in range(1, 6)
    ]}


def _response(item_id="Q1", **updates):
    ids = [f"{item_id}-R{n}" for n in range(1, 4)]
    result = {"rating": 6, "pre_display_text": "My own words.", "final_text": "My final view.",
              "selected_rationale_ids": [ids[0]], "not_selected_rationale_ids": ids[1:],
              "outcome_ratings": {key: 5 for key in EXPERIENCE_ITEMS}}
    result.update(updates)
    return result


def test_personas_are_reproducible_and_unique():
    first = generate_personas(8, seed=7)
    second = generate_personas(8, seed=7)
    assert [p.to_dict() for p in first] == [p.to_dict() for p in second]
    assert len({p.participant_id for p in first}) == 8
    assert all(1 <= p.ai_trust <= 5 for p in first)


def test_invalid_persona_count_rejected():
    with pytest.raises(ValueError):
        generate_personas(0)


def test_full_config_requires_five_unique_task_items():
    assert len(validate_config(_config())) == 5
    duplicate = _config()
    duplicate["items"][1]["id"] = "Q1"
    with pytest.raises(ValueError, match="Duplicate"):
        validate_config(duplicate)


def test_valid_response_derives_all_four_patterns_and_primary_outcome():
    row = validate_response(_response(), "Q1", "SYN-0001", "A0", {"Q1-R1", "Q1-R2", "Q1-R3"})
    assert row["participated"] is True
    assert row["participation_pattern"] == "both"
    assert row["outcome_ratings.agency"] == 5
    assert row["synthetic"] is True


@pytest.mark.parametrize(
    ("final_text", "selected", "expected"),
    [("Text", [], "self_text_only"), ("", ["Q1-R1"], "suggestions_only"),
     ("Text", ["Q1-R1"], "both"), ("", [], "neither")],
)
def test_contribution_patterns(final_text, selected, expected):
    all_ids = {"Q1-R1", "Q1-R2", "Q1-R3"}
    selected_set = set(selected)
    result = _response(final_text=final_text, selected_rationale_ids=selected,
                       not_selected_rationale_ids=sorted(all_ids - selected_set))
    row = validate_response(result, "Q1", "SYN-0001", "A0", all_ids)
    assert row["participation_pattern"] == expected
    assert row["participated"] == (expected != "neither")


def test_rating_scale_and_experience_ratings_are_validated():
    with pytest.raises(ValueError, match="1 to 7"):
        validate_response(_response(rating=8), "Q1", "SYN-0001", "A0", {"Q1-R1", "Q1-R2", "Q1-R3"})
    bad = _response()
    bad["outcome_ratings"]["agency"] = 8
    with pytest.raises(ValueError, match="agency"):
        validate_response(bad, "Q1", "SYN-0001", "A0", {"Q1-R1", "Q1-R2", "Q1-R3"})


def test_unknown_or_unclassified_rationale_ids_rejected():
    with pytest.raises(ValueError, match="unknown IDs"):
        validate_response(_response(selected_rationale_ids=["UNKNOWN"]), "Q1", "SYN-0001", "A0",
                          {"Q1-R1", "Q1-R2", "Q1-R3"})
    with pytest.raises(ValueError, match="partition"):
        validate_response(_response(not_selected_rationale_ids=["Q1-R2"]), "Q1", "SYN-0001", "A0",
                          {"Q1-R1", "Q1-R2", "Q1-R3"})


class FakeClient:
    model = "fake-test-model"

    def __init__(self):
        self.calls = []

    def complete_json(self, system_prompt, user_prompt):
        payload = json.loads(user_prompt)
        self.calls.append(payload)
        item_id = payload["trial"]["task_id"]
        return _response(item_id, outcome_ratings={key: 4 for key in EXPERIENCE_ITEMS})


def test_full_simulation_runs_five_trials_per_persona_with_all_experience_ratings():
    client = FakeClient()
    rows, errors = run_simulation(_config(), n=2, seed=9, client=client)
    assert errors == []
    assert len(rows) == 10
    for participant in {row["participant_id"] for row in rows}:
        person_rows = [row for row in rows if row["participant_id"] == participant]
        assert len(person_rows) == 5
        assert {row["condition_code"] for row in person_rows} == set(CONDITIONS)
        assert {row["item_id"] for row in person_rows} == {f"Q{i}" for i in range(1, 6)}
        assert all(set(row["outcome_ratings"]) == set(EXPERIENCE_ITEMS) for row in person_rows)


def test_simulation_encodes_condition_specific_inputs_without_condition_code_in_persona_prompt():
    client = FakeClient()
    rows, errors = run_simulation(_config(), n=1, seed=3, client=client)
    assert errors == []
    by_condition = {CONDITIONS[call["trial"]["position"]]: call for call in client.calls}
    assert by_condition["A1"]["trial"]["task_context"] == ""
    assert "behavior_summary" not in by_condition["A4"]["trial"]
    assert by_condition["A2"]["trial"]["generation_context_available_to_assistant"]["explicit_self_input_priority_instruction"] is False
    assert "does not prompt reflection" in by_condition["A3"]["trial"]["reflection_interval_instruction"]
    assert "Reflection prompt" in by_condition["A0"]["trial"]["reflection_interval_instruction"]
    assert all("condition" not in call["trial"] for call in client.calls)
    assert all(row["synthetic"] is True for row in rows)
