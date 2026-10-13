from analysis.power_simulation import (
    paired_exact_p,
    probability_from_odds_ratio,
    simulate_scenario,
)


def test_odds_ratio_conversion_has_expected_direction():
    assert probability_from_odds_ratio(0.5, 1.0) == 0.5
    assert probability_from_odds_ratio(0.5, 2.0) > 0.5
    assert probability_from_odds_ratio(0.5, 0.5) < 0.5


def test_paired_exact_test_handles_no_discordant_pairs():
    assert paired_exact_p([0, 1, 1], [0, 1, 1]) == 1.0


def test_power_simulation_reproducible_and_labels_five_trials():
    first = simulate_scenario(20, repetitions=30, seed=123)
    second = simulate_scenario(20, repetitions=30, seed=123)
    assert first == second
    assert first["trials_per_participant"] == 5
    assert first["holm_contrasts"] == 4
    assert 0 <= first["power_at_least_one_rejected_contrast"] <= 1
    assert 0 <= first["power_all_four_contrasts_rejected"] <= 1
