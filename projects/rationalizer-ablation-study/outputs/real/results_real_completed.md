# Rationalizer ablation study: results report

> **OBSERVED-DATA MODE.** Results were calculated from the supplied application export. Verify exclusions, protocol deviations, and the preregistered analysis plan before final interpretation.

## 1. Dataset and validation

- Mode: real
- Response rows: 75
- Unique participant codes: 15
- Validation issues: 0
- No issues flagged by structural validation.

## 2. Descriptive outcomes

Primary participation is derived as non-empty final text OR at least one selected suggestion. Self-text-only does not prove unaided authorship because the final text may have been edited after suggestions appeared.

| condition_code | n_trials | participation_rate | self_input_before_suggestions_rate | final_text_rate | suggestion_selected_rate | both_rate | self_text_only_rate | suggestions_only_rate | neither_rate | mean_pre_display_characters | mean_final_characters | mean_selected_suggestions | mean_generation_ms | mean_elapsed_ms | mean_task_duration_ms | mean_reflection_wait_ms | mean_agency | mean_authenticity | mean_helpfulness | mean_influence | mean_effort |
| -------------- | -------- | ------------------ | ---------------------------------- | --------------- | ------------------------ | --------- | ------------------- | --------------------- | ------------ | --------------------------- | --------------------- | ------------------------- | ------------------ | --------------- | --------------------- | ----------------------- | ----------- | ----------------- | ---------------- | -------------- | ----------- |
| A0             | 15       | 1.000              | 0.800                              | 0.933           | 0.800                    | 0.733     | 0.200               | 0.067                 | 0.000        | 31.267                      | 83.200                | 0.867                     | 19502.000          | 102591.133      | 157198.400            | 15086.733               | 6.571       | 6.643             | 5.214            | 3.429          | 3.000       |
| A1             | 15       | 1.000              | 0.800                              | 0.800           | 0.733                    | 0.533     | 0.267               | 0.200                 | 0.000        | 41.467                      | 64.333                | 0.800                     | 17565.267          | 84956.133       | 142764.800            | 15053.600               | 6.467       | 6.533             | 3.714            | 2.846          | 2.533       |
| A2             | 15       | 0.933              | 0.533                              | 0.733           | 0.600                    | 0.400     | 0.333               | 0.200                 | 0.067        | 37.200                      | 66.800                | 0.800                     | 21402.133          | 319140.000      | 383380.533            | 15053.733               | 6.533       | 6.733             | 3.923            | 3.214          | 3.000       |
| A3             | 15       | 1.000              | 0.733                              | 0.667           | 0.867                    | 0.533     | 0.133               | 0.333                 | 0.000        | 41.200                      | 50.733                | 1.067                     | 18686.000          | 125252.667      | 190573.733            | 15054.133               | 6.667       | 6.800             | 4.786            | 2.833          | 2.615       |
| A4             | 15       | 0.933              | 0.733                              | 0.867           | 0.733                    | 0.667     | 0.200               | 0.067                 | 0.067        | 32.867                      | 46.067                | 0.933                     | 18272.467          | 95972.133       | 207681.733            | 15056.800               | 6.533       | 6.600             | 4.769            | 3.643          | 2.643       |

### 2.1 Design balance: condition by task and by position

Each cell shows the number of trials, with the participation rate in brackets. Tasks are not equivalent, and the Williams-style schedule balances order only across complete sets of sequences, so small samples can leave conditions unevenly spread over tasks and positions.

**Condition × task**

| condition | Q1 booking | Q2 library | Q3 registration | Q4 basket | Q5 form  |
| --------- | ---------- | ---------- | --------------- | --------- | -------- |
| A0        | 3 (1.00)   | 3 (1.00)   | 3 (1.00)        | 3 (1.00)  | 3 (1.00) |
| A1        | 3 (1.00)   | 3 (1.00)   | 3 (1.00)        | 3 (1.00)  | 3 (1.00) |
| A2        | 3 (1.00)   | 3 (1.00)   | 3 (0.67)        | 3 (1.00)  | 3 (1.00) |
| A3        | 3 (1.00)   | 3 (1.00)   | 3 (1.00)        | 3 (1.00)  | 3 (1.00) |
| A4        | 3 (1.00)   | 3 (1.00)   | 3 (1.00)        | 3 (1.00)  | 3 (0.67) |

**Condition × trial position** (1 = first task in the session)

| condition | position 1 | position 2 | position 3 | position 4 | position 5 |
| --------- | ---------- | ---------- | ---------- | ---------- | ---------- |
| A0        | 3 (1.00)   | 3 (1.00)   | 2 (1.00)   | 3 (1.00)   | 4 (1.00)   |
| A1        | 2 (1.00)   | 3 (1.00)   | 4 (1.00)   | 4 (1.00)   | 2 (1.00)   |
| A2        | 4 (1.00)   | 3 (1.00)   | 2 (1.00)   | 2 (0.50)   | 4 (1.00)   |
| A3        | 3 (1.00)   | 3 (1.00)   | 4 (1.00)   | 3 (1.00)   | 2 (1.00)   |
| A4        | 3 (1.00)   | 3 (1.00)   | 3 (0.67)   | 3 (1.00)   | 3 (1.00)   |

**Participation by task (all conditions)**

| task            | n_trials | participation_rate |
| --------------- | -------- | ------------------ |
| Q1 booking      | 15       | 1.000              |
| Q2 library      | 15       | 1.000              |
| Q3 registration | 15       | 0.933              |
| Q4 basket       | 15       | 1.000              |
| Q5 form         | 15       | 0.933              |

**Participation by trial position (all conditions)**

| position | n_trials | participation_rate |
| -------- | -------- | ------------------ |
| 1        | 15       | 1.000              |
| 2        | 15       | 1.000              |
| 3        | 15       | 0.933              |
| 4        | 15       | 0.933              |
| 5        | 15       | 1.000              |

### 2.2 Prompt-version sensitivity

The rationale-generation prompt gained extra evidence-grounding sentences during data collection (v1 = original, v2 = evidence-grounding-v2), while the logged prompt_template_version label stayed the same. The version for each participant is detected by rebuilding every context-free generation prompt with both frozen prompt versions and matching its sha256 against the logged prompt_sha256. Only prompts without task context can be rebuilt (in practice the A1 trial), so each participant's label rests on one trial and assumes the version did not change within a session. The split below is descriptive only; no tests are run because the version groups are tiny and version is confounded with recruitment order.

**Participants per detected prompt version**

| prompt_version | n_participants | participants                                         |
| -------------- | -------------- | ---------------------------------------------------- |
| v1             | 6              | P001, P002, P003, P004, P005, P007                   |
| v2             | 9              | P006, P008, P009, P010, P011, P012, P013, P014, P015 |

**Participation and response-pattern rates by prompt version and condition**

| prompt_version | condition | n_trials | participation_rate | both_rate | self_text_only_rate | suggestions_only_rate | neither_rate |
| -------------- | --------- | -------- | ------------------ | --------- | ------------------- | --------------------- | ------------ |
| v1             | A0        | 6        | 1.000              | 0.667     | 0.167               | 0.167                 | 0.000        |
| v1             | A1        | 6        | 1.000              | 0.500     | 0.333               | 0.167                 | 0.000        |
| v1             | A2        | 6        | 0.833              | 0.500     | 0.167               | 0.167                 | 0.167        |
| v1             | A3        | 6        | 1.000              | 0.500     | 0.167               | 0.333                 | 0.000        |
| v1             | A4        | 6        | 0.833              | 0.667     | 0.167               | 0.000                 | 0.167        |
| v2             | A0        | 9        | 1.000              | 0.778     | 0.222               | 0.000                 | 0.000        |
| v2             | A1        | 9        | 1.000              | 0.556     | 0.222               | 0.222                 | 0.000        |
| v2             | A2        | 9        | 1.000              | 0.333     | 0.444               | 0.222                 | 0.000        |
| v2             | A3        | 9        | 1.000              | 0.556     | 0.111               | 0.333                 | 0.000        |
| v2             | A4        | 9        | 1.000              | 0.667     | 0.222               | 0.111                 | 0.000        |

## 3. Primary outcome: planned A0 contrasts

### 3.1 Logistic GEE

Participant-clustered marginal logistic GEE adjusts for condition, task item and trial position. Odds ratios above 1 indicate higher odds of participation in the ablation than A0. Holm adjustment covers the four planned contrasts.

The planned GEE is not reported because it is not estimable: non-finite estimates (outcome separation). This happens when a condition has 0% or 100% participation.

### 3.1b Fallback: Firth-penalised logistic regression

Added after data were viewed because the planned GEE was not estimable. Same terms as the GEE (condition vs A0, task item, trial position). Firth penalisation gives finite estimates when one condition has 0% or 100% participation. Intervals are participant-level percentile bootstrap 95% CIs (2,000 resamples), which respect the repeated-measures design. p-values are penalised likelihood-ratio tests that treat trials as independent, Holm-adjusted across the four contrasts; read them together with the intervals.

Complete sessions: 15.

| contrast | ablation_condition | n_complete_participants | log_odds_difference_ablation_minus_a0 | odds_ratio_ablation_vs_a0 | odds_ratio_bootstrap_ci_low | odds_ratio_bootstrap_ci_high | p_penalised_lrt | p_holm_adjusted |
| -------- | ------------------ | ----------------------- | ------------------------------------- | ------------------------- | --------------------------- | ---------------------------- | --------------- | --------------- |
| A0 vs A1 | A1                 | 15                      | 0.164                                 | 1.178                     | 0.151                       | 12.555                       | 0.932           | 1.000           |
| A0 vs A2 | A2                 | 15                      | -1.136                                | 0.321                     | 0.018                       | 1.148                        | 0.452           | 1.000           |
| A0 vs A3 | A3                 | 15                      | -0.005                                | 0.995                     | 0.103                       | 2.548                        | 0.998           | 1.000           |
| A0 vs A4 | A4                 | 15                      | -1.076                                | 0.341                     | 0.003                       | 1.202                        | 0.466           | 1.000           |

### 3.2 Paired exact McNemar sensitivity analysis

Risk difference is ablation minus A0; intervals are participant-level bootstrap 95% CIs. Exact McNemar p-values are Holm-adjusted across four contrasts.

Complete sessions: 15.

| contrast | ablation_condition | n_complete_participants | a0_participation_rate | ablation_participation_rate | risk_difference_ablation_minus_a0 | risk_difference_bootstrap_ci_low | risk_difference_bootstrap_ci_high | a0_only_discordant | ablation_only_discordant | discordant_pairs | p_exact_mcnemar | p_holm_adjusted |
| -------- | ------------------ | ----------------------- | --------------------- | --------------------------- | --------------------------------- | -------------------------------- | --------------------------------- | ------------------ | ------------------------ | ---------------- | --------------- | --------------- |
| A0 vs A1 | A1                 | 15                      | 1.000                 | 1.000                       | 0.000                             | 0.000                            | 0.000                             | 0                  | 0                        | 0                | 1.000           | 1.000           |
| A0 vs A2 | A2                 | 15                      | 1.000                 | 0.933                       | -0.067                            | -0.200                           | 0.000                             | 1                  | 0                        | 1                | 1.000           | 1.000           |
| A0 vs A3 | A3                 | 15                      | 1.000                 | 1.000                       | 0.000                             | 0.000                            | 0.000                             | 0                  | 0                        | 0                | 1.000           | 1.000           |
| A0 vs A4 | A4                 | 15                      | 1.000                 | 0.933                       | -0.067                            | -0.200                           | 0.000                             | 1                  | 0                        | 1                | 1.000           | 1.000           |

## 4. Secondary 1–7 user ratings

Friedman tests are omnibus within-participant tests across conditions. Paired Wilcoxon tests compare each ablation with A0; Holm adjustment is applied within each rating measure.

### 4.1 Omnibus tests and condition means

| measure             | n  | friedman_chi_square | df | p_value | kendalls_W | mean_A0 | mean_A1 | mean_A2 | mean_A3 | mean_A4 |
| ------------------- | -- | ------------------- | -- | ------- | ---------- | ------- | ------- | ------- | ------- | ------- |
| Agency              | 14 | 1.939               | 4  | 0.747   | 0.035      | 6.571   | 6.429   | 6.571   | 6.643   | 6.643   |
| Authenticity        | 14 | 7.836               | 4  | 0.098   | 0.140      | 6.643   | 6.500   | 6.786   | 6.786   | 6.714   |
| Helpfulness         | 11 | 9.529               | 4  | 0.049   | 0.217      | 5.182   | 3.909   | 4.182   | 4.818   | 4.909   |
| Perceived influence | 10 | 7.500               | 4  | 0.112   | 0.188      | 3.500   | 3.100   | 3.800   | 3.100   | 4.200   |
| Mental effort       | 13 | 2.959               | 4  | 0.565   | 0.057      | 2.846   | 2.231   | 3.000   | 2.615   | 2.769   |

### 4.2 Planned paired contrasts

| measure             | contrast | n  | mean_A0 | mean_ablation | mean_difference | p_unadjusted | p_holm_within_measure |
| ------------------- | -------- | -- | ------- | ------------- | --------------- | ------------ | --------------------- |
| Agency              | A1 vs A0 | 14 | 6.571   | 6.429         | -0.143          | 0.593        | 1.000                 |
| Agency              | A2 vs A0 | 14 | 6.571   | 6.571         | 0.000           | 1.000        | 1.000                 |
| Agency              | A3 vs A0 | 14 | 6.571   | 6.643         | 0.071           | 1.000        | 1.000                 |
| Agency              | A4 vs A0 | 14 | 6.571   | 6.643         | 0.071           | 0.655        | 1.000                 |
| Authenticity        | A1 vs A0 | 14 | 6.643   | 6.500         | -0.143          | 0.480        | 1.000                 |
| Authenticity        | A2 vs A0 | 14 | 6.643   | 6.786         | 0.143           | 0.317        | 1.000                 |
| Authenticity        | A3 vs A0 | 14 | 6.643   | 6.786         | 0.143           | 0.655        | 1.000                 |
| Authenticity        | A4 vs A0 | 14 | 6.643   | 6.714         | 0.071           | 0.655        | 1.000                 |
| Helpfulness         | A1 vs A0 | 11 | 5.182   | 3.909         | -1.273          | 0.100        | 0.398                 |
| Helpfulness         | A2 vs A0 | 11 | 5.182   | 4.182         | -1.000          | 0.141        | 0.422                 |
| Helpfulness         | A3 vs A0 | 11 | 5.182   | 4.818         | -0.364          | 0.531        | 1.000                 |
| Helpfulness         | A4 vs A0 | 11 | 5.182   | 4.909         | -0.273          | 0.875        | 1.000                 |
| Perceived influence | A1 vs A0 | 10 | 3.500   | 3.100         | -0.400          | 0.516        | 1.000                 |
| Perceived influence | A2 vs A0 | 10 | 3.500   | 3.800         | 0.300           | 0.531        | 1.000                 |
| Perceived influence | A3 vs A0 | 10 | 3.500   | 3.100         | -0.400          | 0.656        | 1.000                 |
| Perceived influence | A4 vs A0 | 10 | 3.500   | 4.200         | 0.700           | 0.250        | 1.000                 |
| Mental effort       | A1 vs A0 | 13 | 2.846   | 2.231         | -0.615          | 0.391        | 1.000                 |
| Mental effort       | A2 vs A0 | 13 | 2.846   | 3.000         | 0.154           | 0.498        | 1.000                 |
| Mental effort       | A3 vs A0 | 13 | 2.846   | 2.615         | -0.231          | 0.734        | 1.000                 |
| Mental effort       | A4 vs A0 | 13 | 2.846   | 2.769         | -0.077          | 0.945        | 1.000                 |

## 5. Interpretation and limitations

Report effect estimates and confidence intervals alongside p-values. A p-value is not the probability that a hypothesis is true, and a non-significant result is not proof of no effect. Do not select whichever candidate model gives the preferred result. The task bank contains different fictional tasks; counterbalancing does not make tasks equivalent. Inspect condition-by-item and condition-by-position patterns, sparse outcomes, convergence, and missingness.

The rating items are project-specific and unvalidated unless the protocol documents otherwise. Clicks and selections alone do not establish trust, influence, authorship, or rationale quality. Small pilot samples are useful for checking feasibility and pipeline behavior, not automatically for reliable effect estimation.

This script does not decide exclusions or replace the approved/preregistered analysis plan.
