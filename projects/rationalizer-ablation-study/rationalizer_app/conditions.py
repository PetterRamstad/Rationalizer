"""Frozen experimental manipulations for the five-condition study."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Condition:
    code: str
    name: str
    rich_context: bool
    behavior_notes: bool
    prioritize_self_input: bool
    reflection_seconds: int


# A0 is the reference. Each ablation changes exactly one intended component.
# Freeze this matrix before preregistration; document and version any changes.
CONDITIONS = {
    "A0": Condition("A0", "Full Rationalizer", True, True, True, 15),
    "A1": Condition("A1", "Reduced context", False, True, True, 15),
    "A2": Condition("A2", "No self-input prioritization", True, True, False, 15),
    "A3": Condition("A3", "No mandatory reflection", True, True, True, 0),
    "A4": Condition("A4", "No behavioral grounding", True, False, True, 15),
}


def get_condition(code: str) -> Condition:
    try:
        return CONDITIONS[code]
    except KeyError as exc:
        raise ValueError(f"Unknown condition: {code}") from exc
