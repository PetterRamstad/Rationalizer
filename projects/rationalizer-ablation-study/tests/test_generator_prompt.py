from rationalizer_app.conditions import get_condition
from rationalizer_app.generator import build_prompt
from rationalizer_app.schemas import GenerateRequest


def make_request(**overrides):
    payload = {
        "participant_code": "SYNTH-PROMPT-001",
        "condition": "A0",
        "item_id": "Q3",
        "item_text": "The next step in the process was clear.",
        "rating": 7,
        "scale_labels": "1 = strongly disagree; 7 = strongly agree",
        "task_context": "The page said a verification link had been sent.",
        "behavior_notes": "The participant opened the next-step instructions.",
        "self_input": "I knew what to do after I found the instructions.",
    }
    payload.update(overrides)
    return GenerateRequest(**payload)


def test_prompt_anchors_candidates_in_item_rating_and_participant_words():
    request = make_request()
    prompt = build_prompt(request, get_condition("A0"))

    assert request.item_text in prompt
    assert "Participant rating: 7" in prompt
    assert request.self_input in prompt
    assert "primary anchor" in prompt
    assert "differ in meaning or emphasis" in prompt
    assert "three non-empty strings" in prompt


def test_prompt_without_self_input_does_not_invent_a_participant_explanation():
    request = make_request(self_input="")
    prompt = build_prompt(request, get_condition("A0"))

    assert "Participant's own explanation:" not in prompt
    assert "has not supplied their own explanation" in prompt
    assert "Do not imply that they said anything" in prompt


def test_self_input_prioritization_remains_an_ablation():
    request = make_request()

    full_system_prompt = build_prompt(request, get_condition("A0"))
    no_prioritization_prompt = build_prompt(request, get_condition("A2"))

    assert "primary anchor" in full_system_prompt
    assert "without an explicit instruction to prioritize" in no_prioritization_prompt
    assert "primary anchor" not in no_prioritization_prompt


def test_context_and_behavior_notes_follow_assigned_condition():
    request = make_request()

    full_system_prompt = build_prompt(request, get_condition("A0"))
    reduced_context_prompt = build_prompt(request, get_condition("A1"))
    no_behavior_prompt = build_prompt(request, get_condition("A4"))

    assert request.task_context in full_system_prompt
    assert request.task_context not in reduced_context_prompt
    assert request.behavior_notes in full_system_prompt
    assert request.behavior_notes not in no_behavior_prompt


def test_prior_selected_and_rejected_candidates_are_used_to_avoid_repetition():
    request = make_request(
        chosen_rationales=["I found the instructions easy to follow."],
        rejected_rationales=["The page made the next step obvious."],
    )
    prompt = build_prompt(request, get_condition("A0"))

    assert "Previously selected candidates" in prompt
    assert request.chosen_rationales[0] in prompt
    assert "Previously rejected candidates" in prompt
    assert request.rejected_rationales[0] in prompt
