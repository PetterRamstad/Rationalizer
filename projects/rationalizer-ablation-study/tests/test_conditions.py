from rationalizer_app.conditions import CONDITIONS, get_condition
from rationalizer_app.generator import build_prompt
from rationalizer_app.schemas import GenerateRequest


def sample_request():
    return GenerateRequest(
        participant_code="SYNTHETIC-001",
        condition="A0",
        item_id="Q1",
        item_text="The booking process was easy to understand.",
        rating=5,
        task_context="RICH CONTEXT MARKER",
        behavior_notes="BEHAVIOR NOTES MARKER",
        self_input="INITIAL RATIONALE MARKER",
    )


def test_five_conditions_and_reflection_timing():
    assert set(CONDITIONS) == {"A0", "A1", "A2", "A3", "A4"}
    assert get_condition("A0").reflection_seconds == 15
    assert get_condition("A3").reflection_seconds == 0
    assert all(get_condition(code).reflection_seconds == 15 for code in ("A0", "A1", "A2", "A4"))


def test_each_ablation_changes_one_component():
    full = get_condition("A0")
    for code in ("A1", "A2", "A3", "A4"):
        condition = get_condition(code)
        diffs = [
            condition.rich_context != full.rich_context,
            condition.behavior_notes != full.behavior_notes,
            condition.prioritize_self_input != full.prioritize_self_input,
            condition.reflection_seconds != full.reflection_seconds,
        ]
        assert sum(diffs) == 1, (code, diffs)


def test_a1_removes_only_rich_context():
    req = sample_request()
    assert "RICH CONTEXT MARKER" in build_prompt(req, get_condition("A0"))
    assert "RICH CONTEXT MARKER" not in build_prompt(req, get_condition("A1"))
    prompt = build_prompt(req, get_condition("A1"))
    assert req.item_text in prompt
    assert req.scale_labels in prompt
    assert "BEHAVIOR NOTES MARKER" in prompt
    assert "INITIAL RATIONALE MARKER" in prompt


def test_a2_supplies_input_without_priority_instruction():
    prompt = build_prompt(sample_request(), get_condition("A2"))
    assert "INITIAL RATIONALE MARKER" in prompt
    assert "ordinary context" in prompt
    assert "Prioritize and build on" not in prompt


def test_a4_omits_behavior_notes():
    prompt = build_prompt(sample_request(), get_condition("A4"))
    assert "BEHAVIOR NOTES MARKER" not in prompt
    assert "INITIAL RATIONALE MARKER" in prompt


def test_prompt_asks_for_three_candidates():
    assert "exactly three" in build_prompt(sample_request(), get_condition("A0"))
