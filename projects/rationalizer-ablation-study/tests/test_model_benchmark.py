from analysis.model_benchmark import prompt_manipulation_checks, synthetic_request


def test_benchmark_prompt_checks_pass_and_use_synthetic_only_cases():
    request = synthetic_request(0, "A0")
    assert request.participant_code.startswith("SYNTHETIC-BENCH-")
    assert "SYNTHETIC_" in request.self_input
    assert set(prompt_manipulation_checks().values()) == {True}
