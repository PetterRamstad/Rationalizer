"""Simulate the full five-trial Rationalizer protocol using fictional personas.

This is a software-test fixture generator, not a model of real human behavior.
Each synthetic persona completes five trials, one per condition, with task-to-condition
mapping rotated deterministically across personas. All five post-trial experience items
are simulated alongside the task-specific rating and rationale behavior.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .llm_client import OllamaClient
from .personas import generate_personas

CONDITIONS = ["A0", "A1", "A2", "A3", "A4"]
EXPERIENCE_ITEMS = ["agency", "authenticity", "helpfulness", "influence", "effort"]
SYSTEM_PROMPT = """You simulate one fictional participant for software testing, not a real person.
Stay broadly consistent with the supplied behavioral profile without caricaturing it.
Return JSON only. Do not assume a condition is better. Use only information available in
the assigned condition. Synthetic output is not evidence of real human behavior."""

TRAIT_GUIDANCE = {
    "technology_familiarity": "Higher values mean more comfort navigating digital interfaces.",
    "ai_trust": "Higher values mean greater initial trust in AI suggestions, not automatic agreement.",
    "time_pressure": "Higher values mean stronger preference for a quick, low-effort interaction.",
    "explanation_preference": "Higher values mean greater preference for detailed explanations.",
    "rationale_selectivity": "Higher values mean the persona is more selective about which suggestions it would use.",
    "evaluation_style": "Use this style as a soft tendency, not a fixed stereotype.",
    "response_verbosity": "Concise means brief wording; moderate means a few details; detailed means more elaboration when rationale is provided.",
}
EXPERIENCE_QUESTIONS = {
    "agency": "I felt in control of my final explanation.",
    "authenticity": "My final explanation reflects my own view.",
    "helpfulness": "The suggestions helped me express my reasoning.",
    "influence": "The suggestions influenced how I explained my rating.",
    "effort": "Writing this explanation required mental effort.",
}


def describe_persona(persona: dict[str, Any]) -> dict[str, Any]:
    """Give the model the meaning of each synthetic trait, not only its numeric value."""
    return {
        "profile": persona,
        "trait_interpretation": {
            key: f"{TRAIT_GUIDANCE[key]} Assigned value: {value}."
            for key, value in persona.items() if key in TRAIT_GUIDANCE
        },
    }


def validate_config(config: dict[str, Any]) -> list[dict[str, Any]]:
    items = config.get("items")
    if not isinstance(items, list) or len(items) != 5:
        raise ValueError("Full-protocol config must contain exactly five task-rating items (Q1-Q5)")
    seen_item_ids: set[str] = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"].strip():
            raise ValueError("Each item needs a non-empty string id")
        if item["id"] in seen_item_ids:
            raise ValueError(f"Duplicate questionnaire item id: {item['id']}")
        seen_item_ids.add(item["id"])
        if not isinstance(item.get("prompt"), str) or not item["prompt"].strip():
            raise ValueError(f"Item {item['id']} needs a non-empty prompt")
        if not isinstance(item.get("task_instruction"), str) or not item["task_instruction"].strip():
            raise ValueError(f"Item {item['id']} needs a task_instruction")
        if not isinstance(item.get("behavior_summary"), str) or not item["behavior_summary"].strip():
            raise ValueError(f"Item {item['id']} needs a fictional behavior_summary for condition-fidelity testing")
        options = item.get("rationale_options", [])
        if not isinstance(options, list) or len(options) != 3:
            raise ValueError(f"Item {item['id']} must define exactly three rationale options for schema testing")
        option_ids = []
        for option in options:
            if not isinstance(option, dict) or not isinstance(option.get("id"), str) or not option["id"].strip():
                raise ValueError(f"Every rationale option for {item['id']} needs a non-empty string id")
            if not isinstance(option.get("text"), str) or not option["text"].strip():
                raise ValueError(f"Every rationale option for {item['id']} needs non-empty text")
            option_ids.append(option["id"])
        if len(option_ids) != len(set(option_ids)):
            raise ValueError(f"Duplicate rationale option id in item {item['id']}")
    if seen_item_ids != {f"Q{i}" for i in range(1, 6)}:
        raise ValueError("Full-protocol config must contain IDs Q1, Q2, Q3, Q4 and Q5")
    return sorted(items, key=lambda item: item["id"])


def validate_response(
    result: dict[str, Any],
    item_id: str,
    participant_id: str,
    condition: str,
    valid_option_ids: set[str] | None = None,
) -> dict[str, Any]:
    rating = result.get("rating")
    if not isinstance(rating, int) or isinstance(rating, bool) or not 1 <= rating <= 7:
        raise ValueError("rating must be an integer from 1 to 7, matching the study scale")
    pre_text = result.get("pre_display_text", "")
    final_text = result.get("final_text", "")
    selected = result.get("selected_rationale_ids", [])
    not_selected = result.get("not_selected_rationale_ids", [])
    if not isinstance(pre_text, str) or not isinstance(final_text, str):
        raise ValueError("pre_display_text and final_text must be strings")
    for key, value in (("selected_rationale_ids", selected), ("not_selected_rationale_ids", not_selected)):
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            raise ValueError(f"{key} must be a list of strings")
        if len(value) != len(set(value)):
            raise ValueError(f"{key} must not contain duplicates")
    if set(selected) & set(not_selected):
        raise ValueError("A rationale option cannot be both selected and not selected")
    if valid_option_ids is not None:
        unknown = (set(selected) | set(not_selected)) - valid_option_ids
        if unknown:
            raise ValueError(f"Rationale IDs contain unknown IDs: {sorted(unknown)}")
        if set(selected) | set(not_selected) != valid_option_ids:
            raise ValueError("Selected and not-selected IDs must partition all rationale options")
    experience = result.get("outcome_ratings")
    if not isinstance(experience, dict) or set(experience) != set(EXPERIENCE_ITEMS):
        raise ValueError(f"outcome_ratings must contain exactly {EXPERIENCE_ITEMS}")
    for key, value in experience.items():
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 7:
            raise ValueError(f"outcome_ratings.{key} must be an integer from 1 to 7")
    completion = bool(final_text.strip()) or bool(selected)
    pattern = (
        "both" if final_text.strip() and selected else
        "self_text_only" if final_text.strip() else
        "suggestions_only" if selected else "neither"
    )
    return {
        "participant_id": participant_id,
        "participant_code": participant_id,
        "condition": condition,
        "condition_code": condition,
        "item_id": item_id,
        "rating": rating,
        "pre_display_text": pre_text,
        "self_input_to_model": pre_text,
        "final_text": final_text,
        "selected_rationales": selected,
        "selected_rationale_ids": selected,
        "not_selected_rationales": not_selected,
        "not_selected_rationale_ids": not_selected,
        "rationale_participation": completion,
        "participated": completion,
        "completion_outcome": completion,
        "participation_pattern": pattern,
        "outcome_ratings": experience,
        **{f"outcome_ratings.{key}": value for key, value in experience.items()},
        "synthetic": True,
    }


def run_simulation(config: dict[str, Any], n: int, seed: int, client: OllamaClient) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    items = validate_config(config)
    personas = [p.to_dict() for p in generate_personas(n, seed)]
    rows: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    # Each persona sees each task once and each condition once. Rotation is deterministic.
    for person_index, persona in enumerate(personas):
        for position, condition in enumerate(CONDITIONS):
            item = items[(person_index + position) % len(items)]
            payload = {
                "persona": describe_persona(persona),
                "trial": {
                    "position": position,
                    "task_id": item["id"],
                    "task_instruction": item["task_instruction"],
                    "questionnaire_item": item["prompt"],
                    # A1 removes added task context from the generation input.
                    "task_context": "" if condition == "A1" else item.get("context", ""),
                    # A4 retains logged behavior in the fixture but withholds it from the generation input.
                    **({"behavior_summary": item["behavior_summary"]} if condition != "A4" else {}),
                    "reflection_interval_instruction": (
                        "Reflection prompt: consider which actions or information influenced your rating. "
                        "You may write your optional explanation during this interval."
                        if condition != "A3" else
                        "Please wait for the same interval. You may write your optional explanation; "
                        "the interface does not prompt reflection on why you gave the rating."
                    ),
                    "generation_context_available_to_assistant": {
                        "added_task_context": condition != "A1",
                        "observed_behavior_summary": condition != "A4",
                        "explicit_self_input_priority_instruction": condition != "A2"
                    },
                },
                "rationale_options": item["rationale_options"],
                "post_trial_experience_items": EXPERIENCE_QUESTIONS,
                "scale": "1 = strongly disagree; 7 = strongly agree",
                "response_schema": {
                    "rating": "integer 1-7 for the task-specific item",
                    "pre_display_text": "participant's own optional text before suggestions appear, possibly empty",
                    "final_text": "editable final explanation, possibly empty",
                    "selected_rationale_ids": "IDs selected from supplied options, possibly empty",
                    "not_selected_rationale_ids": "all supplied option IDs not selected",
                    "outcome_ratings": {key: "integer 1-7" for key in EXPERIENCE_ITEMS},
                },
                "instruction": (
                    "Return one JSON object with keys rating, pre_display_text, final_text, "
                    "selected_rationale_ids, not_selected_rationale_ids and outcome_ratings. "
                    "Use the persona traits as soft tendencies, not deterministic rules. Do not force "
                    "participation. Selected and not-selected IDs must partition the three supplied "
                    "rationale option IDs. Keep the task rating and five experience ratings conceptually "
                    "separate. Rate effort as perceived effort, not as a positive/negative quality score."
                ),
            }
            try:
                result = client.complete_json(SYSTEM_PROMPT, json.dumps(payload, ensure_ascii=False))
                valid_ids = {option["id"] for option in item["rationale_options"]}
                row = validate_response(result, item["id"], persona["participant_id"], condition, valid_ids)
                row.update({
                    "trial_position": position,
                    "sequence_index": person_index % 10,
                    "item_rotation": person_index % 5,
                    "model": client.model,
                    "seed": seed,
                    "persona": persona,
                    "task_context": "" if condition == "A1" else item.get("context", ""),
                    "task_background_context": item.get("context", ""),
                    "behavior_summary_logged": item["behavior_summary"],
                    "behavior_summary_in_prompt": condition != "A4",
                    "added_task_context_in_prompt": condition != "A1",
                    "prioritize_self_input_instruction": condition != "A2",
                    "guided_reflection_cue": condition != "A3",
                    "task_instruction": item["task_instruction"],
                    "reflection_interval_instruction": (
                        "guided_reflection" if condition != "A3" else "neutral_wait"
                    ),
                    "reflection_wait_ms": 15000,
                    "synthetic": True,
                })
                rows.append(row)
            except Exception as exc:
                errors.append({
                    "participant_id": persona["participant_id"], "condition": condition,
                    "item_id": item["id"], "trial_position": position,
                    "error": f"{type(exc).__name__}: {exc}",
                })
    return rows, errors


def write_outputs(rows: list[dict[str, Any]], errors: list[dict[str, Any]], output_dir: str | Path) -> tuple[Path, Path, Path]:
    import pandas as pd
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    csv_path = output / f"synthetic_responses_{run_id}.csv"
    json_path = output / f"synthetic_responses_{run_id}.json"
    errors_path = output / f"synthetic_errors_{run_id}.json"
    pd.DataFrame(rows).to_csv(csv_path, index=False)
    json_path.write_text(json.dumps(rows, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    errors_path.write_text(json.dumps(errors, indent=2, ensure_ascii=False), encoding="utf-8")
    return csv_path, json_path, errors_path
