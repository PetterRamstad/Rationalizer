import csv
import json as json_module
from pathlib import Path

from analysis.model_benchmark import (
    DEFAULT_CASES_PER_CONDITION,
    REVIEW_SCORE_FIELDS,
    SYNTHETIC_CASES,
    prompt_manipulation_checks,
    run_benchmark,
    synthetic_request,
)


def test_case_bank_covers_ratings_self_input_context_and_behavior_profiles():
    assert DEFAULT_CASES_PER_CONDITION == 10
    assert len(SYNTHETIC_CASES) == 10
    assert {case["rating"] for case in SYNTHETIC_CASES} == {2, 4, 6}
    assert {case["self_input_type"] for case in SYNTHETIC_CASES} == {
        "empty",
        "short",
        "detailed",
    }
    assert {case["context_profile"] for case in SYNTHETIC_CASES} == {
        "rich",
        "limited",
        "sparse",
    }
    assert {case["behavior_profile"] for case in SYNTHETIC_CASES} == {
        "single_action",
        "multiple_actions",
        "limited_evidence",
    }
    assert len({case["scenario_id"] for case in SYNTHETIC_CASES}) == 10


def test_same_synthetic_case_is_used_across_conditions_and_prompt_checks_pass():
    for condition in ("A0", "A1", "A2", "A3", "A4"):
        request = synthetic_request(0, condition)
        assert request.item_id == "Q1"
        assert request.rating == 2
        assert request.self_input == SYNTHETIC_CASES[0]["self_input"]
        assert request.task_context == SYNTHETIC_CASES[0]["task_context"]
        assert request.behavior_notes == SYNTHETIC_CASES[0]["behavior_notes"]
        assert request.participant_code.startswith("SYNTHETIC-BENCH-")
    assert all(prompt_manipulation_checks().values())


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeBenchmarkClient:
    def __init__(self, timeout=120):
        self.timeout = timeout
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def get(self, url):
        assert url.endswith("/api/tags")
        return FakeResponse({"models": [{"name": "test-model:1"}]})

    def post(self, url, json):
        assert url.endswith("/api/chat")
        self.calls.append(json)
        return FakeResponse(
            {
                "message": {
                    "content": json_module.dumps(
                        {
                            "rationales": [
                                "I could follow the information shown.",
                                "I used the displayed details to understand the task.",
                                "The available instructions clarified what to do next.",
                            ]
                        }
                    )
                }
            }
        )


def test_benchmark_writes_metrics_and_structured_qualitative_review(tmp_path, monkeypatch):
    import analysis.model_benchmark as benchmark

    client = FakeBenchmarkClient()
    monkeypatch.setattr(
        benchmark.httpx,
        "Client",
        lambda timeout=120: client,
    )

    prefix = tmp_path / "expanded"
    summary, paths = run_benchmark(
        "http://ollama.test",
        ["test-model:1"],
        cases_per_condition=2,
        output_prefix=prefix,
    )

    assert len(paths) == 6
    assert all(Path(path).exists() for path in paths)
    model = summary["by_model"][0]
    assert model["calls_attempted"] == 10
    assert model["json_valid_rate"] == 1.0
    assert model["exact_three_nonempty_rate"] == 1.0
    assert model["mean_exact_unique_candidate_fraction"] == 1.0
    assert model["median_exact_unique_candidate_fraction"] == 1.0
    assert len(model["by_condition"]) == 5
    assert all(row["calls_attempted"] == 2 for row in model["by_condition"])
    assert summary["model_selected"] is False
    assert summary["synthetic_only"] is True
    assert len(client.calls) == 10
    assert model["cold_start_request_count"] == 1
    assert model["warm_request_count"] == 9
    assert model["cold_start_latency_seconds"] is not None
    assert model["warm_median_latency_seconds"] is not None
    call_rows = list(csv.DictReader(Path(paths[0]).open(newline="", encoding="utf-8")))
    assert sum(row["latency_phase"] == "cold_start" for row in call_rows) == 1
    assert sum(row["latency_phase"] == "warm" for row in call_rows) == 9

    review_path = Path(paths[3])
    with review_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 10
    assert sorted(int(row["review_order"]) for row in rows) == list(range(1, 11))
    assert "model_requested" not in rows[0]
    assert all(row["review_model_code"].startswith("Model ") for row in rows)
    assert all(row["candidate_1"] for row in rows)
    assert all(row["candidate_2"] for row in rows)
    assert all(row["candidate_3"] for row in rows)
    assert all(row["grounding_score_1_5"] == "" for row in rows)
    assert all(row["reviewer_notes"] == "" for row in rows)
    assert set(REVIEW_SCORE_FIELDS).issubset(rows[0].keys())

    a1 = next(row for row in rows if row["condition_code"] == "A1")
    a4 = next(row for row in rows if row["condition_code"] == "A4")
    a0 = next(row for row in rows if row["condition_code"] == "A0")
    assert a1["context_in_prompt"] == "False"
    assert a4["behavior_in_prompt"] == "False"
    assert a0["context_in_prompt"] == "True"
    assert a0["behavior_in_prompt"] == "True"

    quality_rows = list(csv.DictReader(Path(paths[4]).open(newline="", encoding="utf-8")))
    assert len(quality_rows) == 30
    assert all(row["candidate_text"] for row in quality_rows)
    assert "watch_rule_hits" in quality_rows[0]
    review_key = list(csv.DictReader(Path(paths[5]).open(newline="", encoding="utf-8")))
    assert len(review_key) == 1
    assert review_key[0]["model_requested"] == "test-model:1"
    assert review_key[0]["review_model_code"] in {
        row["review_model_code"] for row in rows
    }
    assert summary["quality_check_summary"]["overall"]["candidate_count"] == 30

    samples = json_module.loads(Path(paths[1]).read_text(encoding="utf-8"))
    assert len(samples["samples"]) == 10
    assert samples["samples"][0]["scenario_id"] == SYNTHETIC_CASES[0]["scenario_id"]


def test_benchmark_limits_cases_to_fixed_case_bank(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="fixed synthetic case-bank size"):
        run_benchmark(
            "http://ollama.test",
            ["test-model:1"],
            cases_per_condition=len(SYNTHETIC_CASES) + 1,
            output_prefix=tmp_path / "too-many",
        )
