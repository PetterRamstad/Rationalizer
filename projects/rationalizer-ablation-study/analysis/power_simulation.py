"""Scenario-based power sensitivity for five repeated binary participation outcomes.

The Gaussian-copula latent correlation is an assumption, not the observed binary
ICC. Defaults are illustrative only, not estimates from Rationalizer or a final
sample-size recommendation.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest, norm
from statsmodels.stats.multitest import multipletests

CONDITIONS = ["A0", "A1", "A2", "A3", "A4"]
ABLATIONS = ["A1", "A2", "A3", "A4"]


def probability_from_odds_ratio(p_control, odds_ratio):
    if not 0 < p_control < 1:
        raise ValueError("baseline participation must be between 0 and 1.")
    if odds_ratio <= 0:
        raise ValueError("odds ratio must be positive.")
    return odds_ratio * p_control / (1.0 - p_control + odds_ratio * p_control)


def paired_exact_p(control, treatment):
    control = np.asarray(control, dtype=int)
    treatment = np.asarray(treatment, dtype=int)
    if control.shape != treatment.shape:
        raise ValueError("Paired outcome arrays must have the same shape.")
    gain = int(((control == 0) & (treatment == 1)).sum())
    loss = int(((control == 1) & (treatment == 0)).sum())
    discordant = gain + loss
    return float(binomtest(gain, discordant, p=0.5).pvalue) if discordant else 1.0


def simulate_scenario(
    sample_size,
    baseline_participation=0.60,
    odds_ratio=1.5,
    latent_rho=0.30,
    repetitions=1000,
    alpha=0.05,
    seed=42,
):
    """Estimate Holm-adjusted rejection rates for four planned paired contrasts."""
    if sample_size < 2:
        raise ValueError("sample_size must be at least 2.")
    if repetitions < 1:
        raise ValueError("repetitions must be at least 1.")
    if not 0 <= latent_rho < 1:
        raise ValueError("latent_rho must be in [0, 1).")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1).")

    p_ablation = probability_from_odds_ratio(baseline_participation, odds_ratio)
    probabilities = np.array([baseline_participation] + [p_ablation] * 4)
    thresholds = norm.ppf(probabilities)
    correlation = np.full((5, 5), latent_rho, dtype=float)
    np.fill_diagonal(correlation, 1.0)
    rng = np.random.default_rng(seed)

    rejects = np.zeros(4, dtype=int)
    any_reject = 0
    all_reject = 0
    for _ in range(repetitions):
        latent = rng.multivariate_normal(np.zeros(5), correlation, size=sample_size)
        observed = (latent < thresholds).astype(int)
        p_values = [
            paired_exact_p(observed[:, 0], observed[:, index]) for index in range(1, 5)
        ]
        adjusted = multipletests(p_values, alpha=alpha, method="holm")[1]
        current = adjusted < alpha
        rejects += current.astype(int)
        any_reject += int(current.any())
        all_reject += int(current.all())

    powers = rejects / repetitions
    any_power = any_reject / repetitions
    return {
        "sample_size_participants": sample_size,
        "trials_per_participant": 5,
        "baseline_participation_assumption": baseline_participation,
        "common_ablation_odds_ratio_assumption": odds_ratio,
        "derived_ablation_participation_probability": p_ablation,
        "latent_normal_within_person_rho": latent_rho,
        "alpha_familywise": alpha,
        "holm_contrasts": 4,
        "repetitions": repetitions,
        **{
            f"power_A0_vs_{condition}": float(power)
            for condition, power in zip(ABLATIONS, powers)
        },
        "power_at_least_one_rejected_contrast": any_power,
        "power_all_four_contrasts_rejected": all_reject / repetitions,
        "mcse_any_rejection_power": float(
            np.sqrt(any_power * (1 - any_power) / repetitions)
        ),
    }


def run_grid(sample_sizes, baseline, odds_ratio, rhos, repetitions, seed):
    rows = []
    scenario_index = 0
    for rho in rhos:
        for size in sample_sizes:
            rows.append(
                simulate_scenario(
                    sample_size=size,
                    baseline_participation=baseline,
                    odds_ratio=odds_ratio,
                    latent_rho=rho,
                    repetitions=repetitions,
                    seed=seed + scenario_index,
                )
            )
            scenario_index += 1
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sample-sizes", nargs="+", type=int, default=[20, 30, 40, 50, 60, 80, 100]
    )
    parser.add_argument(
        "--baseline",
        type=float,
        default=0.60,
        help="Illustrative baseline participation.",
    )
    parser.add_argument(
        "--odds-ratio",
        type=float,
        default=1.5,
        help="Illustrative ablation odds ratio.",
    )
    parser.add_argument(
        "--rhos",
        nargs="+",
        type=float,
        default=[0.1, 0.3, 0.5],
        help="Illustrative latent correlations.",
    )
    parser.add_argument("--repetitions", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="analysis/power_simulation_scenarios.csv")
    args = parser.parse_args()

    if args.repetitions < 1:
        parser.error("--repetitions must be at least one.")
    if any(size < 2 for size in args.sample_sizes):
        parser.error("All sample sizes must be at least two.")
    if any(not 0 <= rho < 1 for rho in args.rhos):
        parser.error("Every rho must be in [0, 1).")

    frame = run_grid(
        args.sample_sizes,
        args.baseline,
        args.odds_ratio,
        args.rhos,
        args.repetitions,
        args.seed,
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    print(frame.to_string(index=False))
    print("\nInterpretation guardrails:")
    print("- Results are scenarios, not an empirical sample-size recommendation.")
    print(
        "- Justify baseline, effect, dependence, exclusion rule and primary test before preregistration."
    )
    print("- Latent-normal rho is not the observed binary ICC.")
    print("- Power for any contrast and all four contrasts are different targets.")
    print(f"\nWrote: {output}")


if __name__ == "__main__":
    main()
