"""Synthetic-only Ollama benchmark for candidate Llama model tags.

The fixed case bank varies ratings, self-input presence/detail, task-context
availability, and observed-interaction evidence. Every model and condition
receives the same selected cases. The benchmark does not select a study model.
"""

import argparse
import json
import random
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pandas as pd

from rationalizer_app.conditions import CONDITIONS
from rationalizer_app.generator import (
    GENERATOR_PROMPT_VERSION,
    build_prompt,
    parse_rationales,
)
from rationalizer_app.schemas import GenerateRequest
from analysis.benchmark_quality_checks import (
    QUALITY_CHECK_COLUMNS,
    evaluate_candidates,
    summarize_quality_checks,
)

DEFAULT_MODELS = ["llama3.2:3b", "llama3.1:8b"]
DEFAULT_BASE_URL = "http://127.0.0.1:11434"
DEFAULT_CASES_PER_CONDITION = 10

# The first five cases cover each task once. The second five repeat those task
# items with different evidence profiles. The bank deliberately includes empty,
# short, and detailed self-input; ratings 2, 4, and 6; and rich, limited, and
# sparse context/interaction evidence. All entries are fictional.
SYNTHETIC_CASES = [
    {
        "scenario_id": "Q1_low_short_rich_multiple",
        "item_id": "Q1",
        "item_text": "The booking process was easy to understand.",
        "rating": 2,
        "stance": "negative",
        "self_input": "I had trouble finding the cancellation terms.",
        "self_input_type": "short",
        "context_profile": "rich",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional booking page: compare the displayed "
            "price, locate cancellation terms, and inspect the booking summary."
        ),
        "behavior_profile": "multiple_actions",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: opened the booking summary and then opened "
            "the cancellation details panel."
        ),
    },
    {
        "scenario_id": "Q2_neutral_empty_limited_single",
        "item_id": "Q2",
        "item_text": "The information was enough to make a decision.",
        "rating": 4,
        "stance": "neutral_or_uncertain",
        "self_input": "",
        "self_input_type": "empty",
        "context_profile": "limited",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional library page showing book availability "
            "and pickup-location details."
        ),
        "behavior_profile": "single_action",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: opened the availability section."
        ),
    },
    {
        "scenario_id": "Q3_high_detailed_rich_multiple",
        "item_id": "Q3",
        "item_text": "The next step in the process was clear.",
        "rating": 6,
        "stance": "positive",
        "self_input": (
            "The confirmation page showed the next step clearly, so I knew what "
            "to do after registering."
        ),
        "self_input_type": "detailed",
        "context_profile": "rich",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional registration confirmation page with "
            "a confirmation message, account summary, and a labelled next-step link."
        ),
        "behavior_profile": "multiple_actions",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: read the confirmation details and opened "
            "the next-step link."
        ),
    },
    {
        "scenario_id": "Q4_low_detailed_sparse_single",
        "item_id": "Q4",
        "item_text": "The service gave enough feedback after an action.",
        "rating": 2,
        "stance": "negative",
        "self_input": (
            "After adding an item, I could not tell whether the basket had updated."
        ),
        "self_input_type": "detailed",
        "context_profile": "sparse",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional food-basket page."
        ),
        "behavior_profile": "single_action",
        "behavior_notes": "OBSERVED_ACTION_MARKER: clicked the add-item control.",
    },
    {
        "scenario_id": "Q5_high_short_limited_multiple",
        "item_id": "Q5",
        "item_text": "The instructions made the task clear.",
        "rating": 6,
        "stance": "positive",
        "self_input": "The pickup-location instructions were straightforward.",
        "self_input_type": "short",
        "context_profile": "limited",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional form with a pickup-location selector "
            "and a submission instruction."
        ),
        "behavior_profile": "multiple_actions",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: selected a pickup location and submitted "
            "the fictional form."
        ),
    },
    {
        "scenario_id": "Q1_neutral_empty_sparse_limited_evidence",
        "item_id": "Q1",
        "item_text": "The booking process was easy to understand.",
        "rating": 4,
        "stance": "neutral_or_uncertain",
        "self_input": "",
        "self_input_type": "empty",
        "context_profile": "sparse",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional booking page."
        ),
        "behavior_profile": "limited_evidence",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: one click on the price-details control was "
            "recorded; no further interaction details are available."
        ),
    },
    {
        "scenario_id": "Q2_low_short_rich_multiple",
        "item_id": "Q2",
        "item_text": "The information was enough to make a decision.",
        "rating": 2,
        "stance": "negative",
        "self_input": "I could not tell whether the book was available for pickup.",
        "self_input_type": "short",
        "context_profile": "rich",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional library page showing availability "
            "status for several branches, pickup options, and item details."
        ),
        "behavior_profile": "multiple_actions",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: opened availability details, changed the "
            "branch filter, and returned to the results."
        ),
    },
    {
        "scenario_id": "Q3_high_empty_limited_limited_evidence",
        "item_id": "Q3",
        "item_text": "The next step in the process was clear.",
        "rating": 6,
        "stance": "positive",
        "self_input": "",
        "self_input_type": "empty",
        "context_profile": "limited",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional registration confirmation page "
            "displaying a next-step instruction."
        ),
        "behavior_profile": "limited_evidence",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: the confirmation page was opened; no further "
            "interaction details are available."
        ),
    },
    {
        "scenario_id": "Q4_neutral_short_sparse_limited_evidence",
        "item_id": "Q4",
        "item_text": "The service gave enough feedback after an action.",
        "rating": 4,
        "stance": "mixed",
        "self_input": (
            "The basket updated, although I had to check the page to confirm it."
        ),
        "self_input_type": "short",
        "context_profile": "sparse",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional food-basket page."
        ),
        "behavior_profile": "limited_evidence",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: the add-item control was clicked; no further "
            "interaction details are available."
        ),
    },
    {
        "scenario_id": "Q5_low_detailed_rich_multiple",
        "item_id": "Q5",
        "item_text": "The instructions made the task clear.",
        "rating": 2,
        "stance": "negative",
        "self_input": (
            "The instructions did not explain how to change the pickup location "
            "before submitting."
        ),
        "self_input_type": "detailed",
        "context_profile": "rich",
        "task_context": (
            "ADDED_CONTEXT_MARKER. Fictional form with pickup-location options, "
            "an editable location selector, and a final submission step."
        ),
        "behavior_profile": "limited_evidence",
        "behavior_notes": (
            "OBSERVED_ACTION_MARKER: the pickup-location selector was opened; "
            "no selection or submission event was recorded."
        ),
    },
]

REVIEW_SCORE_FIELDS = [
    "grounding_score_1_5",
    "rating_consistency_score_1_5",
    "self_input_continuity_score_1_5",
    "candidate_diversity_score_1_5",
    "neutrality_score_1_5",
    "condition_fidelity_score_1_5",
    "unsupported_claims_yes_no",
    "reviewer_notes",
]


def synthetic_case_metadata(case_index):
    """Return a copy of one fixed synthetic case, without mutable shared state."""
    if case_index < 0 or case_index >= len(SYNTHETIC_CASES):
        raise IndexError(
            f"case_index must be between 0 and {len(SYNTHETIC_CASES) - 1}."
        )
    return dict(SYNTHETIC_CASES[case_index])


def synthetic_request(case_index, condition_code):
    """Build the same case input for every condition and model."""
    case = synthetic_case_metadata(case_index)
    return GenerateRequest(
        participant_code=(
            f"SYNTHETIC-BENCH-{case_index:03d}-{condition_code}"
        ),
        condition=condition_code,
        item_id=case["item_id"],
        item_text=case["item_text"],
        rating=case["rating"],
        scale_labels="1 = strongly disagree; 7 = strongly agree",
        task_context=case["task_context"],
        behavior_notes=case["behavior_notes"],
        self_input=case["self_input"],
        chosen_rationales=[],
        rejected_rationales=[],
    )


def prompt_manipulation_checks():
    """Check the prompt builder against representative populated and empty cases."""
    populated = synthetic_request(0, "A0")
    empty_self_input = synthetic_request(1, "A0")
    prompts = {
        code: build_prompt(populated, condition)
        for code, condition in CONDITIONS.items()
    }
    empty_prompt = build_prompt(empty_self_input, CONDITIONS["A0"])
    return {
        "all_conditions_include_item_rating_and_scale": all(
            populated.item_text in prompt
            and "Participant rating:" in prompt
            and "Scale:" in prompt
            for prompt in prompts.values()
        ),
        "all_conditions_distinguish_page_features_from_user_experience": all(
            "not proof that the participant read, understood, used, or benefited" in prompt
            and "A recorded click or opening event supports only that recorded interaction" in prompt
            for prompt in prompts.values()
        ),
        "A1_omits_added_context": "ADDED_CONTEXT_MARKER" not in prompts["A1"],
        "A0_includes_added_context": "ADDED_CONTEXT_MARKER" in prompts["A0"],
        "A4_omits_behavior_summary": "OBSERVED_ACTION_MARKER" not in prompts["A4"],
        "A0_includes_behavior_summary": "OBSERVED_ACTION_MARKER" in prompts["A0"],
        "A2_keeps_self_input_without_priority_instruction": (
            populated.self_input in prompts["A2"]
            and "participant's own explanation as ordinary context" in prompts["A2"]
            and "Give explicit priority" not in prompts["A2"]
        ),
        "A0_explicitly_prioritizes_self_input": (
            populated.self_input in prompts["A0"]
            and "Give explicit priority" in prompts["A0"]
        ),
        "empty_self_input_does_not_imply_participant_explanation": (
            "has not supplied their own explanation" in empty_prompt
            and "Do not imply that they said anything" in empty_prompt
        ),
    }


def installed_model_names(payload):
    return {
        entry.get("name", "")
        for entry in payload.get("models", [])
        if entry.get("name")
    }


def _empty_metric_summary(group):
    attempted_statuses = {
        "ok",
        "invalid_json",
        "invalid_output",
        "request_failed",
    }
    attempted = group[group["status"].isin(attempted_statuses)]
    latency = pd.to_numeric(attempted["latency_seconds"], errors="coerce").dropna()
    distinctness = pd.to_numeric(
        group.loc[group["status"] == "ok", "unique_candidate_fraction"],
        errors="coerce",
    ).dropna()
    return {
        "calls_attempted": int(len(attempted)),
        "json_valid_rate": (
            float(pd.to_numeric(attempted["json_valid"], errors="coerce").fillna(0).mean())
            if len(attempted)
            else None
        ),
        "exact_three_nonempty_rate": (
            float(
                pd.to_numeric(
                    attempted["exactly_three_nonempty"], errors="coerce"
                ).fillna(0).mean()
            )
            if len(attempted)
            else None
        ),
        "median_latency_seconds": float(latency.median()) if len(latency) else None,
        "p95_latency_seconds": (
            float(latency.quantile(0.95)) if len(latency) else None
        ),
        "cold_start_request_count": int(
            (attempted.get("latency_phase", pd.Series(dtype=str)) == "cold_start").sum()
        ),
        "cold_start_latency_seconds": (
            float(
                pd.to_numeric(
                    attempted.loc[attempted.get("latency_phase") == "cold_start", "latency_seconds"],
                    errors="coerce",
                ).dropna().iloc[0]
            )
            if len(attempted) and (attempted.get("latency_phase") == "cold_start").any()
            else None
        ),
        "warm_request_count": int(
            (attempted.get("latency_phase", pd.Series(dtype=str)) == "warm").sum()
        ),
        "warm_median_latency_seconds": (
            float(
                pd.to_numeric(
                    attempted.loc[attempted.get("latency_phase") == "warm", "latency_seconds"],
                    errors="coerce",
                ).dropna().median()
            )
            if len(attempted) and (attempted.get("latency_phase") == "warm").any()
            else None
        ),
        "warm_p95_latency_seconds": (
            float(
                pd.to_numeric(
                    attempted.loc[attempted.get("latency_phase") == "warm", "latency_seconds"],
                    errors="coerce",
                ).dropna().quantile(0.95)
            )
            if len(attempted) and (attempted.get("latency_phase") == "warm").any()
            else None
        ),
        "mean_exact_unique_candidate_fraction": (
            float(distinctness.mean()) if len(distinctness) else None
        ),
        "median_exact_unique_candidate_fraction": (
            float(distinctness.median()) if len(distinctness) else None
        ),
        "valid_outputs_with_distinctness_metric": int(len(distinctness)),
        "request_failure_count": int(
            (group["status"] == "request_failed").sum()
        ),
        "invalid_json_count": int((group["status"] == "invalid_json").sum()),
        "invalid_output_count": int((group["status"] == "invalid_output").sum()),
        "not_installed_count": int(
            (group["status"] == "not_installed_exact_tag").sum()
        ),
    }


def _review_row(model, condition_code, condition, case, case_index, status, error, candidates):
    return {
        "model_requested": model,
        "condition_code": condition_code,
        "case_index": case_index,
        "scenario_id": case["scenario_id"],
        "item_id": case["item_id"],
        "item_text": case["item_text"],
        "rating": case["rating"],
        "stance_profile": case["stance"],
        "self_input_type": case["self_input_type"],
        "self_input": case["self_input"],
        "context_profile": case["context_profile"],
        "task_context_supplied": case["task_context"],
        "context_in_prompt": bool(condition.rich_context and case["task_context"]),
        "behavior_profile": case["behavior_profile"],
        "behavior_notes_supplied": case["behavior_notes"],
        "behavior_in_prompt": bool(condition.behavior_notes and case["behavior_notes"]),
        "self_input_priority_instruction": bool(
            condition.prioritize_self_input and case["self_input"].strip()
        ),
        "guided_reflection_condition": bool(condition.guided_reflection),
        "status": status,
        "error": error,
        "candidate_1": candidates[0] if len(candidates) > 0 else "",
        "candidate_2": candidates[1] if len(candidates) > 1 else "",
        "candidate_3": candidates[2] if len(candidates) > 2 else "",
        **{field: "" for field in REVIEW_SCORE_FIELDS},
    }


def run_benchmark(base_url, models, cases_per_condition, output_prefix, timeout=120):
    """Run the fixed synthetic case bank through each installed exact model tag."""
    if cases_per_condition < 1 or cases_per_condition > len(SYNTHETIC_CASES):
        raise ValueError(
            "cases_per_condition must be between 1 and "
            f"{len(SYNTHETIC_CASES)} (the fixed synthetic case-bank size)."
        )
    if not models:
        raise ValueError("At least one exact Ollama model tag must be provided.")

    base_url = base_url.rstrip("/")
    timestamp = datetime.now(UTC).isoformat()
    checks = prompt_manipulation_checks()
    if not all(checks.values()):
        raise RuntimeError("Static prompt-manipulation checks failed: " + repr(checks))

    records, samples, review_rows, quality_rows = [], [], [], []
    with httpx.Client(timeout=timeout) as client:
        tags_response = client.get(base_url + "/api/tags")
        tags_response.raise_for_status()
        installed = installed_model_names(tags_response.json())

        for requested_model in models:
            if requested_model not in installed:
                records.append(
                    {
                        "timestamp_utc": timestamp,
                        "model_requested": requested_model,
                        "model_used": "",
                        "condition_code": "",
                        "case_index": "",
                        "scenario_id": "",
                        "status": "not_installed_exact_tag",
                        "latency_seconds": "",
                        "json_valid": False,
                        "exactly_three_nonempty": False,
                        "unique_candidate_fraction": "",
                        "error": (
                            "Exact tag absent from Ollama /api/tags; "
                            "install it explicitly."
                        ),
                    }
                )
                continue

            request_sequence_for_model = 0
            for condition_code, condition in CONDITIONS.items():
                for case_index in range(cases_per_condition):
                    case = synthetic_case_metadata(case_index)
                    req = synthetic_request(case_index, condition_code)
                    body = {
                        "model": requested_model,
                        "messages": [
                            {
                                "role": "system",
                                "content": (
                                    "Generate optional neutral rationale candidates "
                                    "for synthetic research-software tests. Do not "
                                    "claim real personal experiences."
                                ),
                            },
                            {"role": "user", "content": build_prompt(req, condition)},
                        ],
                        "stream": False,
                        "format": "json",
                        "options": {"temperature": 0.2},
                    }
                    started = time.perf_counter()
                    record = {
                        "timestamp_utc": timestamp,
                        "model_requested": requested_model,
                        "model_used": requested_model,
                        "condition_code": condition_code,
                        "case_index": case_index,
                        "scenario_id": case["scenario_id"],
                        "request_sequence_for_model": request_sequence_for_model + 1,
                        "latency_phase": (
                            "cold_start" if request_sequence_for_model == 0 else "warm"
                        ),
                        "status": "request_failed",
                        "latency_seconds": "",
                        "json_valid": False,
                        "exactly_three_nonempty": False,
                        "unique_candidate_fraction": "",
                        "error": "",
                    }
                    candidates = []
                    try:
                        response = client.post(base_url + "/api/chat", json=body)
                        response.raise_for_status()
                        content = response.json().get("message", {}).get("content", "")
                        # Separate syntactic JSON validity from schema compliance.
                        json.loads(content)
                        record["json_valid"] = True
                        candidates = parse_rationales(content)
                        record["exactly_three_nonempty"] = (
                            len(candidates) == 3
                            and all(candidate.strip() for candidate in candidates)
                        )
                        normalized = {
                            " ".join(candidate.casefold().split())
                            for candidate in candidates
                        }
                        record["unique_candidate_fraction"] = round(
                            len(normalized) / len(candidates), 3
                        )
                        record["status"] = "ok"
                        samples.append(
                            {
                                "model": requested_model,
                                "condition_code": condition_code,
                                "case_index": case_index,
                                "scenario_id": case["scenario_id"],
                                "case_profile": {
                                    "rating": case["rating"],
                                    "stance": case["stance"],
                                    "self_input_type": case["self_input_type"],
                                    "context_profile": case["context_profile"],
                                    "behavior_profile": case["behavior_profile"],
                                },
                                "candidates": candidates,
                            }
                        )
                    except json.JSONDecodeError as error:
                        record["status"] = "invalid_json"
                        record["error"] = str(error)
                    except ValueError as error:
                        record["status"] = "invalid_output"
                        record["error"] = str(error)
                    except Exception as error:
                        record["status"] = "request_failed"
                        record["error"] = f"{type(error).__name__}: {error}"
                    finally:
                        record["latency_seconds"] = round(
                            time.perf_counter() - started, 3
                        )
                    if record["status"] == "ok":
                        quality_rows.extend(
                            evaluate_candidates(
                                requested_model,
                                condition_code,
                                case,
                                condition,
                                candidates,
                            )
                        )
                    request_sequence_for_model += 1
                    records.append(record)
                    review_rows.append(
                        _review_row(
                            requested_model,
                            condition_code,
                            condition,
                            case,
                            case_index,
                            record["status"],
                            record["error"],
                            candidates,
                        )
                    )

    prefix = Path(output_prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    calls_path = Path(str(prefix) + "_calls.csv")
    samples_path = Path(str(prefix) + "_synthetic_outputs.json")
    summary_path = Path(str(prefix) + "_summary.json")
    review_path = Path(str(prefix) + "_qualitative_review.csv")
    quality_path = Path(str(prefix) + "_quality_checks.csv")
    review_key_path = Path(str(prefix) + "_review_key.csv")

    frame = pd.DataFrame(records)
    frame.to_csv(calls_path, index=False)
    # Randomize rows and replace exact model tags with neutral codes in the
    # reviewer-facing sheet. Keep the code key separate from the review file.
    random.SystemRandom().shuffle(review_rows)
    model_order = list(dict.fromkeys(
        row["model_requested"] for row in review_rows
    ))
    random.SystemRandom().shuffle(model_order)
    model_codes = {
        model: f"Model {index + 1:02d}"
        for index, model in enumerate(model_order)
    }
    blinded_rows = []
    for review_order, review_row in enumerate(review_rows, start=1):
        blinded = {
            key: value
            for key, value in review_row.items()
            if key != "model_requested"
        }
        blinded["review_model_code"] = model_codes[review_row["model_requested"]]
        blinded["review_order"] = review_order
        blinded_rows.append(blinded)
    pd.DataFrame(blinded_rows).to_csv(review_path, index=False)
    pd.DataFrame(quality_rows, columns=QUALITY_CHECK_COLUMNS).to_csv(
        quality_path, index=False
    )
    pd.DataFrame(
        [
            {"review_model_code": code, "model_requested": model}
            for model, code in model_codes.items()
        ],
        columns=["review_model_code", "model_requested"],
    ).to_csv(review_key_path, index=False)

    selected_cases = SYNTHETIC_CASES[:cases_per_condition]
    summary = {
        "timestamp_utc": timestamp,
        "ollama_base_url": base_url,
        "generator_prompt_version": GENERATOR_PROMPT_VERSION,
        "generation_settings": {
            "temperature": 0.2,
            "format": "json",
            "stream": False,
            "timeout_seconds": timeout,
        },
        "requested_models": models,
        "cases_per_condition": cases_per_condition,
        "conditions": list(CONDITIONS),
        "case_bank_size": len(SYNTHETIC_CASES),
        "selected_scenarios": [
            {
                "scenario_id": case["scenario_id"],
                "item_id": case["item_id"],
                "rating": case["rating"],
                "stance": case["stance"],
                "self_input_type": case["self_input_type"],
                "context_profile": case["context_profile"],
                "behavior_profile": case["behavior_profile"],
            }
            for case in selected_cases
        ],
        "synthetic_only": True,
        "model_selected": False,
        "static_prompt_checks": checks,
        "by_model": [],
        "distinctness_metric_note": (
            "Exact normalized string uniqueness after case-folding and whitespace "
            "normalization. This is a surface-form diagnostic, not semantic diversity."
        ),
        "qualitative_review_file": str(review_path),
        "blind_review_key_file": str(review_key_path),
        "quality_checks_file": str(quality_path),
        "quality_check_summary": summarize_quality_checks(quality_rows),
        "qualitative_review_order": (
            "Rows are randomized after generation and exact model tags are replaced "
            "with neutral codes. Keep the separate review-key file away from reviewers "
            "until scoring is complete."
        ),
        "qualitative_review_score_fields": REVIEW_SCORE_FIELDS,
        "guardrails": [
            "No participant data was used.",
            "The tool does not select a winner.",
            "Exact normalized distinctness does not establish semantic diversity.",
            "Manually review grounding, rating consistency, self-input continuity, "
            "candidate diversity, neutrality, and condition fidelity.",
            "Freeze the exact chosen model tag and settings before human data collection.",
        ],
    }

    for model in models:
        group = frame[frame["model_requested"] == model]
        model_summary = {
            "model_requested": model,
            **_empty_metric_summary(group),
            "by_condition": [],
        }
        for condition_code in CONDITIONS:
            condition_group = group[group["condition_code"] == condition_code]
            model_summary["by_condition"].append(
                {
                    "condition_code": condition_code,
                    **_empty_metric_summary(condition_group),
                }
            )
        summary["by_model"].append(model_summary)

    samples_path.write_text(
        json.dumps(
            {
                "warning": (
                    "Synthetic outputs are engineering review material, not "
                    "participant or study evidence."
                ),
                "samples": samples,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary, [
        calls_path,
        samples_path,
        summary_path,
        review_path,
        quality_path,
        review_key_path,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    parser.add_argument(
        "--cases-per-condition",
        type=int,
        default=DEFAULT_CASES_PER_CONDITION,
        help=f"Use 1-{len(SYNTHETIC_CASES)} fixed cases per condition (default: all).",
    )
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--output-prefix", default="analysis/model_benchmark")
    args = parser.parse_args()
    if args.cases_per_condition < 1 or args.cases_per_condition > len(SYNTHETIC_CASES):
        parser.error(
            f"--cases-per-condition must be between 1 and {len(SYNTHETIC_CASES)}."
        )
    summary, paths = run_benchmark(
        args.base_url,
        args.models,
        args.cases_per_condition,
        args.output_prefix,
        args.timeout,
    )
    print(json.dumps(summary, indent=2))
    print("Wrote:")
    for path in paths:
        print(" -", path)


if __name__ == "__main__":
    main()
