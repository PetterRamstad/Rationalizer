"""Synthetic-only Ollama benchmark for candidate Llama model tags.

No participant data is loaded. This tool reports schema/latency diagnostics and
does not choose the study model automatically. Manually inspect the outputs.
"""

import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pandas as pd

from rationalizer_app.conditions import CONDITIONS
from rationalizer_app.generator import build_prompt, parse_rationales
from rationalizer_app.schemas import GenerateRequest

DEFAULT_MODELS = ["llama3.2:3b", "llama3.1:8b"]
DEFAULT_BASE_URL = "http://127.0.0.1:11434"


def synthetic_request(case_index, condition_code):
    tasks = [
        (
            "The booking process was easy to understand.",
            "Fictional booking page: inspect price and cancellation terms.",
        ),
        (
            "The information was enough to make a decision.",
            "Fictional library page: inspect availability and pickup details.",
        ),
        (
            "The next step in the process was clear.",
            "Fictional registration confirmation: find next steps.",
        ),
        (
            "The service gave enough feedback after an action.",
            "Fictional food basket: add one item and inspect feedback.",
        ),
        (
            "The instructions made the task clear.",
            "Fictional form: choose a pickup location and submit.",
        ),
    ]
    item_text, context = tasks[case_index % len(tasks)]
    return GenerateRequest(
        participant_code=f"SYNTHETIC-BENCH-{case_index:03d}",
        condition=condition_code,
        item_id=f"Q{case_index % 5 + 1}",
        item_text=item_text,
        rating=4 + (case_index % 2),
        task_context="ADDED_CONTEXT_MARKER. " + context,
        behavior_notes=f"OBSERVED_ACTION_MARKER_{case_index}: clicked a fictional control and viewed feedback.",
        self_input="SYNTHETIC_SELF_INPUT_MARKER: I noticed the task feedback.",
        chosen_rationales=[],
        rejected_rationales=[],
    )


def prompt_manipulation_checks():
    """Unit-testable checks that each intended prompt element is isolated."""
    req = synthetic_request(0, "A0")
    prompts = {
        code: build_prompt(req, condition) for code, condition in CONDITIONS.items()
    }
    return {
        "all_conditions_include_item_rating_and_scale": all(
            req.item_text in prompt
            and "Participant rating:" in prompt
            and "Scale:" in prompt
            for prompt in prompts.values()
        ),
        "A1_omits_added_context": "ADDED_CONTEXT_MARKER" not in prompts["A1"],
        "A0_includes_added_context": "ADDED_CONTEXT_MARKER" in prompts["A0"],
        "A4_omits_behavior_summary": "OBSERVED_ACTION_MARKER" not in prompts["A4"],
        "A0_includes_behavior_summary": "OBSERVED_ACTION_MARKER" in prompts["A0"],
        "A2_keeps_self_input_without_priority_instruction": (
            "SYNTHETIC_SELF_INPUT_MARKER" in prompts["A2"]
            and "ordinary context" in prompts["A2"]
            and "Give explicit priority" not in prompts["A2"]
        ),
        "A0_explicitly_prioritizes_self_input": (
            "SYNTHETIC_SELF_INPUT_MARKER" in prompts["A0"]
            and "Give explicit priority" in prompts["A0"]
        ),
    }


def installed_model_names(payload):
    return {
        entry.get("name", "")
        for entry in payload.get("models", [])
        if entry.get("name")
    }


def run_benchmark(base_url, models, cases_per_condition, output_prefix, timeout=120):
    base_url = base_url.rstrip("/")
    timestamp = datetime.now(UTC).isoformat()
    checks = prompt_manipulation_checks()
    if not all(checks.values()):
        raise RuntimeError("Static prompt-manipulation checks failed: " + repr(checks))

    records, samples = [], []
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
                        "status": "not_installed_exact_tag",
                        "latency_seconds": "",
                        "json_valid": False,
                        "exactly_three_nonempty": False,
                        "unique_candidate_fraction": "",
                        "error": "Exact tag absent from Ollama /api/tags; install it explicitly.",
                    }
                )
                continue

            for condition_code, condition in CONDITIONS.items():
                for case_index in range(cases_per_condition):
                    req = synthetic_request(case_index, condition_code)
                    body = {
                        "model": requested_model,
                        "messages": [
                            {
                                "role": "system",
                                "content": "Generate optional neutral rationale candidates for synthetic research-software tests. Do not claim real personal experiences.",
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
                        "status": "ok",
                        "latency_seconds": "",
                        "json_valid": False,
                        "exactly_three_nonempty": False,
                        "unique_candidate_fraction": "",
                        "error": "",
                    }
                    try:
                        response = client.post(base_url + "/api/chat", json=body)
                        response.raise_for_status()
                        content = response.json().get("message", {}).get("content", "")
                        record["latency_seconds"] = round(
                            time.perf_counter() - started, 3
                        )
                        candidates = parse_rationales(content)
                        record["json_valid"] = True
                        record["exactly_three_nonempty"] = (
                            all(candidate.strip() for candidate in candidates)
                            and len(candidates) == 3
                        )
                        normalized = {
                            " ".join(candidate.casefold().split())
                            for candidate in candidates
                        }
                        record["unique_candidate_fraction"] = round(
                            len(normalized) / len(candidates), 3
                        )
                        samples.append(
                            {
                                "model": requested_model,
                                "condition_code": condition_code,
                                "case_index": case_index,
                                "candidates": candidates,
                            }
                        )
                    except ValueError as error:
                        record["status"] = "invalid_output"
                        record["latency_seconds"] = round(
                            time.perf_counter() - started, 3
                        )
                        record["error"] = str(error)
                    except Exception as error:
                        record["status"] = "request_failed"
                        record["latency_seconds"] = round(
                            time.perf_counter() - started, 3
                        )
                        record["error"] = f"{type(error).__name__}: {error}"
                    records.append(record)

    prefix = Path(output_prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    calls_path = Path(str(prefix) + "_calls.csv")
    samples_path = Path(str(prefix) + "_synthetic_outputs.json")
    summary_path = Path(str(prefix) + "_summary.json")
    frame = pd.DataFrame(records)
    frame.to_csv(calls_path, index=False)

    summary = {
        "timestamp_utc": timestamp,
        "ollama_base_url": base_url,
        "requested_models": models,
        "cases_per_condition": cases_per_condition,
        "conditions": list(CONDITIONS),
        "synthetic_only": True,
        "model_selected": False,
        "static_prompt_checks": checks,
        "by_model": [],
        "guardrails": [
            "No participant data was used.",
            "The tool does not select a winner.",
            "Manually review grounding, neutrality, redundancy, and condition fidelity.",
            "Freeze the exact chosen model tag and settings before human data collection.",
        ],
    }
    for model in models:
        group = frame[frame["model_requested"] == model]
        valid_calls = group[
            group["status"].isin(["ok", "invalid_output", "request_failed"])
        ]
        latency = pd.to_numeric(
            valid_calls["latency_seconds"], errors="coerce"
        ).dropna()
        json_rate = pd.to_numeric(valid_calls["json_valid"], errors="coerce").fillna(0)
        three_rate = pd.to_numeric(
            valid_calls["exactly_three_nonempty"], errors="coerce"
        ).fillna(0)
        summary["by_model"].append(
            {
                "model_requested": model,
                "calls_attempted": len(valid_calls),
                "json_valid_rate": float(json_rate.mean())
                if len(valid_calls)
                else None,
                "exact_three_nonempty_rate": float(three_rate.mean())
                if len(valid_calls)
                else None,
                "median_latency_seconds": float(latency.median())
                if len(latency)
                else None,
                "p95_latency_seconds": float(latency.quantile(0.95))
                if len(latency)
                else None,
                "request_failure_count": int(
                    (group["status"] == "request_failed").sum()
                ),
                "invalid_output_count": int(
                    (group["status"] == "invalid_output").sum()
                ),
            }
        )
    samples_path.write_text(
        json.dumps(
            {
                "warning": "Synthetic outputs are engineering review material, not participant or study evidence.",
                "samples": samples,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary, [calls_path, samples_path, summary_path]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    parser.add_argument("--cases-per-condition", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--output-prefix", default="analysis/model_benchmark")
    args = parser.parse_args()
    if args.cases_per_condition < 1:
        parser.error("--cases-per-condition must be at least one.")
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
