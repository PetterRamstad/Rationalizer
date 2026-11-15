# Rationalizer ablation study: results report

> **OBSERVED-DATA MODE.** Results were calculated from the supplied application export. Verify exclusions, protocol deviations, and the preregistered analysis plan before final interpretation.

## 1. Dataset and validation

- Mode: real
- Response rows: 45
- Unique participant codes: 9
- Validation issues: 0
- No issues flagged by structural validation.

## 2. Descriptive outcomes

Primary participation is derived as non-empty final text OR at least one selected suggestion. Self-text-only does not prove unaided authorship because the final text may have been edited after suggestions appeared.

| condition_code | n_trials | participation_rate | self_input_before_suggestions_rate | final_text_rate | suggestion_selected_rate | both_rate | self_text_only_rate | suggestions_only_rate | neither_rate | mean_pre_display_characters | mean_final_characters | mean_selected_suggestions | mean_generation_ms | mean_elapsed_ms | mean_task_duration_ms | mean_reflection_wait_ms | mean_agency | mean_authenticity | mean_helpfulness | mean_influence | mean_effort |
| -------------- | -------- | ------------------ | ---------------------------------- | --------------- | ------------------------ | --------- | ------------------- | --------------------- | ------------ | --------------------------- | --------------------- | ------------------------- | ------------------ | --------------- | --------------------- | ----------------------- | ----------- | ----------------- | ---------------- | -------------- | ----------- |
| A0             | 9        | 1.000              | 0.778                              | 0.889           | 0.889                    | 0.778     | 0.111               | 0.111                 | 0.000        | 32.556                      | 72.556                | 1.000                     | 15094.222          | 95403.778       | 140100.778            | 15027.222               | 6.875       | 6.875             | 5.556            | 3.889          | 2.778       |
| A1             | 9        | 1.000              | 0.889                              | 0.889           | 0.667                    | 0.556     | 0.333               | 0.111                 | 0.000        | 52.333                      | 73.333                | 0.667                     | 18995.333          | 88559.556       | 149870.222            | 15023.556               | 6.444       | 6.667             | 3.667            | 3.625          | 3.000       |
| A2             | 9        | 0.889              | 0.444                              | 0.667           | 0.667                    | 0.444     | 0.222               | 0.222                 | 0.111        | 46.889                      | 79.778                | 0.889                     | 21655.778          | 462793.556      | 523983.889            | 15025.667               | 6.444       | 6.778             | 5.000            | 4.000          | 3.500       |
| A3             | 9        | 1.000              | 0.778                              | 0.667           | 0.889                    | 0.556     | 0.111               | 0.333                 | 0.000        | 46.222                      | 52.000                | 1.000                     | 17354.667          | 133077.222      | 196071.222            | 15026.889               | 6.556       | 6.778             | 6.500            | 3.857          | 2.750       |
| A4             | 9        | 0.889              | 0.667                              | 0.778           | 0.778                    | 0.667     | 0.111               | 0.111                 | 0.111        | 34.778                      | 42.000                | 0.778                     | 18666.444          | 92821.222       | 234142.556            | 15025.667               | 6.444       | 6.444             | 5.500            | 4.444          | 2.750       |

### 2.1 Design balance: condition by task and by position

Each cell shows the number of trials, with the participation rate in brackets. Tasks are not equivalent, and the Williams-style schedule balances order only across complete sets of sequences, so small samples can leave conditions unevenly spread over tasks and positions.

**Condition × task**

| condition | Q1 booking | Q2 library | Q3 registration | Q4 basket | Q5 form  |
| --------- | ---------- | ---------- | --------------- | --------- | -------- |
| A0        | 1 (1.00)   | 2 (1.00)   | 2 (1.00)        | 2 (1.00)  | 2 (1.00) |
| A1        | 2 (1.00)   | 1 (1.00)   | 2 (1.00)        | 2 (1.00)  | 2 (1.00) |
| A2        | 2 (1.00)   | 2 (1.00)   | 1 (0.00)        | 2 (1.00)  | 2 (1.00) |
| A3        | 2 (1.00)   | 2 (1.00)   | 2 (1.00)        | 1 (1.00)  | 2 (1.00) |
| A4        | 2 (1.00)   | 2 (1.00)   | 2 (1.00)        | 2 (1.00)  | 1 (0.00) |

**Condition × trial position** (1 = first task in the session)

| condition | position 1 | position 2 | position 3 | position 4 | position 5 |
| --------- | ---------- | ---------- | ---------- | ---------- | ---------- |
| A0        | 1 (1.00)   | 2 (1.00)   | 2 (1.00)   | 2 (1.00)   | 2 (1.00)   |
| A1        | 2 (1.00)   | 2 (1.00)   | 1 (1.00)   | 2 (1.00)   | 2 (1.00)   |
| A2        | 2 (1.00)   | 2 (1.00)   | 2 (1.00)   | 2 (0.50)   | 1 (1.00)   |
| A3        | 2 (1.00)   | 2 (1.00)   | 2 (1.00)   | 1 (1.00)   | 2 (1.00)   |
| A4        | 2 (1.00)   | 1 (1.00)   | 2 (0.50)   | 2 (1.00)   | 2 (1.00)   |

**Participation by task (all conditions)**

| task            | n_trials | participation_rate |
| --------------- | -------- | ------------------ |
| Q1 booking      | 9        | 1.000              |
| Q2 library      | 9        | 1.000              |
| Q3 registration | 9        | 0.889              |
| Q4 basket       | 9        | 1.000              |
| Q5 form         | 9        | 0.889              |

**Participation by trial position (all conditions)**

| position | n_trials | participation_rate |
| -------- | -------- | ------------------ |
| 1        | 9        | 1.000              |
| 2        | 9        | 1.000              |
| 3        | 9        | 0.889              |
| 4        | 9        | 0.889              |
| 5        | 9        | 1.000              |

### 2.2 Prompt-version sensitivity

The rationale-generation prompt gained extra evidence-grounding sentences during data collection (v1 = original, v2 = evidence-grounding-v2), while the logged prompt_template_version label stayed the same. The version for each participant is detected by rebuilding every context-free generation prompt with both frozen prompt versions and matching its sha256 against the logged prompt_sha256. Only prompts without task context can be rebuilt (in practice the A1 trial), so each participant's label rests on one trial and assumes the version did not change within a session. The split below is descriptive only; no tests are run because the version groups are tiny and version is confounded with recruitment order.

**Participants per detected prompt version**

| prompt_version | n_participants | participants                       |
| -------------- | -------------- | ---------------------------------- |
| v1             | 6              | P001, P002, P003, P004, P005, P007 |
| v2             | 3              | P008, P009, P014                   |

**Participation and response-pattern rates by prompt version and condition**

| prompt_version | condition | n_trials | participation_rate | both_rate | self_text_only_rate | suggestions_only_rate | neither_rate |
| -------------- | --------- | -------- | ------------------ | --------- | ------------------- | --------------------- | ------------ |
| v1             | A0        | 6        | 1.000              | 0.667     | 0.167               | 0.167                 | 0.000        |
| v1             | A1        | 6        | 1.000              | 0.500     | 0.333               | 0.167                 | 0.000        |
| v1             | A2        | 6        | 0.833              | 0.500     | 0.167               | 0.167                 | 0.167        |
| v1             | A3        | 6        | 1.000              | 0.500     | 0.167               | 0.333                 | 0.000        |
| v1             | A4        | 6        | 0.833              | 0.667     | 0.167               | 0.000                 | 0.167        |
| v2             | A0        | 3        | 1.000              | 1.000     | 0.000               | 0.000                 | 0.000        |
| v2             | A1        | 3        | 1.000              | 0.667     | 0.333               | 0.000                 | 0.000        |
| v2             | A2        | 3        | 1.000              | 0.333     | 0.333               | 0.333                 | 0.000        |
| v2             | A3        | 3        | 1.000              | 0.667     | 0.000               | 0.333                 | 0.000        |
| v2             | A4        | 3        | 1.000              | 0.667     | 0.000               | 0.333                 | 0.000        |

## 3. Primary outcome: planned A0 contrasts

### 3.1 Logistic GEE

Participant-clustered marginal logistic GEE adjusts for condition, task item and trial position. Odds ratios above 1 indicate higher odds of participation in the ablation than A0. Holm adjustment covers the four planned contrasts.

The planned GEE is not reported because it is not estimable: non-finite estimates (outcome separation). This happens when a condition has 0% or 100% participation.

### 3.1b Fallback: Firth-penalised logistic regression

Added after data were viewed because the planned GEE was not estimable. Same terms as the GEE (condition vs A0, task item, trial position). Firth penalisation gives finite estimates when one condition has 0% or 100% participation. Intervals are participant-level percentile bootstrap 95% CIs (2,000 resamples), which respect the repeated-measures design. p-values are penalised likelihood-ratio tests that treat trials as independent, Holm-adjusted across the four contrasts; read them together with the intervals.

Complete sessions: 9.

| contrast | ablation_condition | n_complete_participants | log_odds_difference_ablation_minus_a0 | odds_ratio_ablation_vs_a0 | odds_ratio_bootstrap_ci_low | odds_ratio_bootstrap_ci_high | p_penalised_lrt | p_holm_adjusted |
| -------- | ------------------ | ----------------------- | ------------------------------------- | ------------------------- | --------------------------- | ---------------------------- | --------------- | --------------- |
| A0 vs A1 | A1                 | 9                       | -0.175                                | 0.840                     | 0.019                       | 14.995                       | 0.931           | 1.000           |
| A0 vs A2 | A2                 | 9                       | -1.132                                | 0.322                     | 0.018                       | 1.192                        | 0.456           | 1.000           |
| A0 vs A3 | A3                 | 9                       | -0.164                                | 0.848                     | 0.053                       | 2.506                        | 0.930           | 1.000           |
| A0 vs A4 | A4                 | 9                       | -1.141                                | 0.319                     | 0.003                       | 1.316                        | 0.441           | 1.000           |

### 3.2 Paired exact McNemar sensitivity analysis

Risk difference is ablation minus A0; intervals are participant-level bootstrap 95% CIs. Exact McNemar p-values are Holm-adjusted across four contrasts.

Complete sessions: 9.

| contrast | ablation_condition | n_complete_participants | a0_participation_rate | ablation_participation_rate | risk_difference_ablation_minus_a0 | risk_difference_bootstrap_ci_low | risk_difference_bootstrap_ci_high | a0_only_discordant | ablation_only_discordant | discordant_pairs | p_exact_mcnemar | p_holm_adjusted |
| -------- | ------------------ | ----------------------- | --------------------- | --------------------------- | --------------------------------- | -------------------------------- | --------------------------------- | ------------------ | ------------------------ | ---------------- | --------------- | --------------- |
| A0 vs A1 | A1                 | 9                       | 1.000                 | 1.000                       | 0.000                             | 0.000                            | 0.000                             | 0                  | 0                        | 0                | 1.000           | 1.000           |
| A0 vs A2 | A2                 | 9                       | 1.000                 | 0.889                       | -0.111                            | -0.333                           | 0.000                             | 1                  | 0                        | 1                | 1.000           | 1.000           |
| A0 vs A3 | A3                 | 9                       | 1.000                 | 1.000                       | 0.000                             | 0.000                            | 0.000                             | 0                  | 0                        | 0                | 1.000           | 1.000           |
| A0 vs A4 | A4                 | 9                       | 1.000                 | 0.889                       | -0.111                            | -0.333                           | 0.000                             | 1                  | 0                        | 1                | 1.000           | 1.000           |

## 4. Secondary 1–7 user ratings

Friedman tests are omnibus within-participant tests across conditions. Paired Wilcoxon tests compare each ablation with A0; Holm adjustment is applied within each rating measure.

### 4.1 Omnibus tests and condition means

| measure             | n | friedman_chi_square | df | p_value | kendalls_W | mean_A0 | mean_A1 | mean_A2 | mean_A3 | mean_A4 |
| ------------------- | - | ------------------- | -- | ------- | ---------- | ------- | ------- | ------- | ------- | ------- |
| Agency              | 8 | 3.149               | 4  | 0.533   | 0.098      | 6.875   | 6.375   | 6.500   | 6.500   | 6.625   |
| Authenticity        | 8 | 4.000               | 4  | 0.406   | 0.125      | 6.875   | 6.625   | 6.875   | 6.750   | 6.625   |
| Helpfulness         | 6 | 12.944              | 4  | 0.012   | 0.539      | 5.667   | 4.000   | 5.167   | 6.500   | 6.000   |
| Perceived influence | 6 | 3.495               | 4  | 0.479   | 0.146      | 4.167   | 4.167   | 4.500   | 4.167   | 5.333   |
| Mental effort       | 8 | 3.800               | 4  | 0.434   | 0.119      | 2.625   | 2.750   | 3.500   | 2.750   | 2.750   |

### 4.2 Planned paired contrasts

| measure             | contrast | n | mean_A0 | mean_ablation | mean_difference | p_unadjusted | p_holm_within_measure |
| ------------------- | -------- | - | ------- | ------------- | --------------- | ------------ | --------------------- |
| Agency              | A1 vs A0 | 8 | 6.875   | 6.375         | -0.500          | 0.500        | 1.000                 |
| Agency              | A2 vs A0 | 8 | 6.875   | 6.500         | -0.375          | 1.000        | 1.000                 |
| Agency              | A3 vs A0 | 8 | 6.875   | 6.500         | -0.375          | 0.500        | 1.000                 |
| Agency              | A4 vs A0 | 8 | 6.875   | 6.625         | -0.250          | 1.000        | 1.000                 |
| Authenticity        | A1 vs A0 | 8 | 6.875   | 6.625         | -0.250          | 0.500        | 1.000                 |
| Authenticity        | A2 vs A0 | 8 | 6.875   | 6.875         | 0.000           | 1.000        | 1.000                 |
| Authenticity        | A3 vs A0 | 8 | 6.875   | 6.750         | -0.125          | 1.000        | 1.000                 |
| Authenticity        | A4 vs A0 | 8 | 6.875   | 6.625         | -0.250          | 1.000        | 1.000                 |
| Helpfulness         | A1 vs A0 | 6 | 5.667   | 4.000         | -1.667          | 0.250        | 1.000                 |
| Helpfulness         | A2 vs A0 | 6 | 5.667   | 5.167         | -0.500          | 0.625        | 1.000                 |
| Helpfulness         | A3 vs A0 | 6 | 5.667   | 6.500         | 0.833           | 0.500        | 1.000                 |
| Helpfulness         | A4 vs A0 | 6 | 5.667   | 6.000         | 0.333           | 1.000        | 1.000                 |
| Perceived influence | A1 vs A0 | 6 | 4.167   | 4.167         | 0.000           | 1.000        | 1.000                 |
| Perceived influence | A2 vs A0 | 6 | 4.167   | 4.500         | 0.333           | 0.750        | 1.000                 |
| Perceived influence | A3 vs A0 | 6 | 4.167   | 4.167         | 0.000           | 1.000        | 1.000                 |
| Perceived influence | A4 vs A0 | 6 | 4.167   | 5.333         | 1.167           | 0.250        | 1.000                 |
| Mental effort       | A1 vs A0 | 8 | 2.625   | 2.750         | 0.125           | 1.000        | 1.000                 |
| Mental effort       | A2 vs A0 | 8 | 2.625   | 3.500         | 0.875           | 0.172        | 0.688                 |
| Mental effort       | A3 vs A0 | 8 | 2.625   | 2.750         | 0.125           | 1.000        | 1.000                 |
| Mental effort       | A4 vs A0 | 8 | 2.625   | 2.750         | 0.125           | 1.000        | 1.000                 |

## 5. Interpretation and limitations

Report effect estimates and confidence intervals alongside p-values. A p-value is not the probability that a hypothesis is true, and a non-significant result is not proof of no effect. Do not select whichever candidate model gives the preferred result. The task bank contains different fictional tasks; counterbalancing does not make tasks equivalent. Inspect condition-by-item and condition-by-position patterns, sparse outcomes, convergence, and missingness.

The rating items are project-specific and unvalidated unless the protocol documents otherwise. Clicks and selections alone do not establish trust, influence, authorship, or rationale quality. Small pilot samples are useful for checking feasibility and pipeline behavior, not automatically for reliable effect estimation.

This script does not decide exclusions or replace the approved/preregistered analysis plan.
