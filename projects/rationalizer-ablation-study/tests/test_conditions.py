from rationalizer_app.conditions import CONDITIONS, get_condition
from rationalizer_app.generator import build_prompt, parse_rationales
from rationalizer_app.schemas import GenerateRequest, SaveResponseRequest


def sample_request():
    return GenerateRequest(
        participant_code="SYNTHETIC-001",
        condition="A0",
        item_id="Q1",
        item_text="The booking process was easy to understand.",
        rating=5,
        task_context="RICH CONTEXT MARKER",
        behavior_notes="OBSERVED ACTION MARKER",
        self_input="INITIAL RATIONALE MARKER",
    )


def test_five_conditions_share_same_wait_but_a3_has_no_guided_reflection():
    assert set(CONDITIONS) == {"A0", "A1", "A2", "A3", "A4"}
    assert all(condition.reflection_seconds == 15 for condition in CONDITIONS.values())
    assert all(CONDITIONS[code].guided_reflection for code in ("A0", "A1", "A2", "A4"))
    assert CONDITIONS["A3"].guided_reflection is False


def test_each_ablation_changes_one_intended_design_component():
    full = get_condition("A0")
    for code in ("A1", "A2", "A3", "A4"):
        condition = get_condition(code)
        diffs = [
            condition.rich_context != full.rich_context,
            condition.behavior_notes != full.behavior_notes,
            condition.prioritize_self_input != full.prioritize_self_input,
            condition.guided_reflection != full.guided_reflection,
        ]
        assert sum(diffs) == 1, (code, diffs)
        assert condition.reflection_seconds == full.reflection_seconds == 15


def test_a1_removes_only_added_context():
    req = sample_request()
    assert "RICH CONTEXT MARKER" in build_prompt(req, get_condition("A0"))
    prompt = build_prompt(req, get_condition("A1"))
    assert "RICH CONTEXT MARKER" not in prompt
    assert req.item_text in prompt
    assert req.scale_labels in prompt
    assert "OBSERVED ACTION MARKER" in prompt
    assert "INITIAL RATIONALE MARKER" in prompt


def test_a2_retains_input_but_removes_explicit_priority_instruction():
    prompt = build_prompt(sample_request(), get_condition("A2"))
    assert "INITIAL RATIONALE MARKER" in prompt
    assert "ordinary context" in prompt
    assert "Give explicit priority" not in prompt


def test_a4_omits_behavior_summary():
    prompt = build_prompt(sample_request(), get_condition("A4"))
    assert "OBSERVED ACTION MARKER" not in prompt
    assert "INITIAL RATIONALE MARKER" in prompt


def test_prompt_requests_three_optional_candidates():
    prompt = build_prompt(sample_request(), get_condition("A0"))
    assert "exactly three" in prompt
    assert "optional rationale candidates" in prompt


def test_initial_explanation_may_be_blank():
    request = GenerateRequest(
        participant_code="SYNTHETIC-002",
        condition="A0",
        item_id="Q1",
        item_text="Statement",
        rating=4,
    )
    assert request.self_input == ""


def test_response_supports_participation_and_user_effect_measures():
    response = SaveResponseRequest(
        participant_code="SYNTHETIC-003",
        condition="A1",
        item_id="Q1",
        item_text="Statement",
        rating=4,
        self_input_to_model="",
        pre_display_text="",
        final_text="",
        selected_rationales=[],
        not_selected_rationales=["Candidate A"],
        outcome_ratings={"agency": 5, "authenticity": "NA", "effort": None},
        time_to_first_character_ms=None,
        reflection_wait_ms=15000,
        generation_ms=800,
        elapsed_ms=18000,
        task_actions=[],
        task_duration_ms=12000,
        trial_position=0,
    )
    assert response.outcome_ratings["agency"] == 5
    assert response.outcome_ratings["authenticity"] == "NA"
    assert response.final_text == ""
    assert response.task_duration_ms == 12000


def test_parse_rationales_accepts_exactly_three_nonempty_strings():
    assert parse_rationales('{"rationales":["one","two","three"]}') == [
        "one",
        "two",
        "three",
    ]


def test_parse_rationales_rejects_invalid_shape():
    import pytest

    with pytest.raises(ValueError):
        parse_rationales('{"rationales":["one","two"]}')


def test_prompt_manipulations_retain_the_intended_shared_fields():
    req = sample_request()
    prompts = {code: build_prompt(req, get_condition(code)) for code in CONDITIONS}
    for prompt in prompts.values():
        assert req.item_text in prompt
        assert req.scale_labels in prompt
        assert "Participant rating:" in prompt
    assert "RICH CONTEXT MARKER" in prompts["A0"]
    assert "RICH CONTEXT MARKER" not in prompts["A1"]
    assert "OBSERVED ACTION MARKER" not in prompts["A4"]
    assert "INITIAL RATIONALE MARKER" in prompts["A2"]
    assert "Give explicit priority" not in prompts["A2"]
