"""Five fixed conditions for a user-effects ablation study."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Condition:
    code: str
    name: str
    rich_context: bool
    behavior_notes: bool
    prioritize_self_input: bool
    reflection_seconds: int
    guided_reflection: bool


# A0 is the full-system reference. Each ablation changes one intended feature.
# Reflection is operationalized as a guided reflection cue versus a duration-
# matched neutral wait, so every condition has the same pre-generation time.
CONDITIONS = {
    "A0": Condition("A0", "Full Rationalizer", True, True, True, 15, True),
    "A1": Condition("A1", "Reduced context", False, True, True, 15, True),
    "A2": Condition("A2", "No self-input prioritization", True, True, False, 15, True),
    "A3": Condition(
        "A3", "Neutral wait, no guided reflection", True, True, True, 15, False
    ),
    "A4": Condition("A4", "No behavior grounding", True, False, True, 15, True),
}


def get_condition(code: str) -> Condition:
    try:
        return CONDITIONS[code]
    except KeyError as exc:
        raise ValueError(f"Unknown condition: {code}") from exc
