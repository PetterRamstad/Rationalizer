# Power and sample-size simulation protocol

## Status

The script is a sensitivity analysis, not a current sample-size recommendation. Baseline participation, meaningful effect and within-person dependence have not been empirically justified. Default CLI values are illustrative starting points only and must not be described as estimates from the Rationalizer paper.

## Model

The power script simulates one binary outcome under each of five within-participant conditions using a Gaussian copula to induce dependence. The four ablations share an assumed odds ratio relative to A0. Exact paired McNemar tests are performed for the A0 contrasts and Holm-adjusted at family-wise alpha .05. The copula parameter is a latent-normal correlation, not the observed binary ICC.

## Inputs to justify

- A0 baseline participation probability.
- Smallest effect of practical interest (odds ratio or risk difference).
- Plausible within-person dependence and sensitivity range.
- Four planned comparisons, family-wise alpha and Holm adjustment.
- Handling of incomplete sessions, interruptions, technical failures and exclusions.
- Target interpretation: power per contrast, power to detect at least one effect, or power to detect all four effects.

Prefer literature and/or permitted feasibility evidence to justify assumptions. If assumptions cannot be justified before the deadline, report scenario curves and limitations rather than one falsely precise sample-size number.

## Example command

From the study project directory:

    python -m analysis.power_simulation --sample-sizes 20 30 40 50 60 80 --baseline 0.60 --odds-ratio 1.5 --rhos 0.1 0.3 0.5 --repetitions 1000 --output analysis/power_simulation_scenarios.csv

The script outputs power per contrast, probability of at least one rejection, probability that all four reject, and Monte Carlo uncertainty for the “at least one” probability.

## Limitations

The scenario model does not incorporate missing trials, period/task effects, condition-specific effects or uncertainty in the assumed parameters beyond the sensitivity grid. The planned GEE is not the exact model being powered by this simulation, so the power analysis is approximate design sensitivity and should be compared with the final analysis plan before preregistration.
