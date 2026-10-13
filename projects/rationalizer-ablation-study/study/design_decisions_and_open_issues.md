# Resolved design choices and open issues

## Resolved decisions

- Main contribution: reproducible, configurable application and experimental artifact.
- Adaptation: preserve core design ideas and document differences from the original paper.
- Conditions: A0 full plus A1 reduced context, A2 no explicit self-input priority, A3 no mandatory reflection, A4 no behavior notes.
- Design: within-participant, conditional on a viable matched item bank and counterbalanced schedule.
- Population: a justified mixture of students and other adults.
- Tasks: realistic but neutral, non-sensitive fictional rating scenarios.
- Outcomes: rationale quality, authenticity/influence, agency/control, usability/helpfulness, suggestion adoption, time/effort.
- Qualitative component: brief open-ended responses at the end; no interviews in current plan.
- Model strategy: choose and validate one local open-weight model; no model comparison.
- Development safety: synthetic data only until approvals and data-handling decisions are complete.
- Target: approximately 12 weeks, extended if review or recruitment requires it.

## Blocking issues before human data collection

1. Define one primary outcome and one primary contrast, or justified co-primary outcomes.
2. Complete power analysis based on scale, smallest meaningful effect, repeated-measures correlation, alpha, power, and planned contrasts.
3. Implement a locked participant-session scheduler with condition/item counterbalancing and server-side assignment validation.
4. Evaluate a sufficient bank of matched, non-identical scenarios.
5. Select and validate the local model; freeze model revision, runtime, prompt templates, sampling settings, and candidate count.
6. Freeze the rater rubric; train independent raters and define agreement/adjudication procedures.
7. Confirm institutional ethics and personal-data requirements, Sikt notification if applicable, legal basis, consent, withdrawal, retention, and deletion.
8. Protect unauthenticated export/admin routes before any non-local use.
9. End-to-end test timing, logging, recovery, and export with synthetic data.
10. Complete preregistration and version the code/protocol.

## Threats to validity

Carryover/practice effects, item-condition confounding, stochastic output, prompt drift, demand characteristics, convenience-sample limits, rater bias, model failures, and timing error. Counterbalance order, freeze prompts/model configuration, use matched non-identical items, and document deviations.
