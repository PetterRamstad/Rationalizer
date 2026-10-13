# Resolved design choices and open issues (version 0.4)

## Core research intention

This is a user-effects ablation study of Rationalizer's component design, not a contest to find which variant produces the best AI rationales. The main evidence concerns users' behavior and experience.

## Current decisions

- Main contribution: reproducible app and evidence about how individual design components affect users.
- Adaptation: preserve/document the source paper's four design goals without claiming exact replication.
- Five conditions: A0 full, A1 reduced context, A2 no explicit self-input prioritization, A3 no enforced reflection wait, A4 no behavior notes.
- Design: within-participant, with condition order and item-condition mapping counterbalanced.
- Population: a justified mix of students and other adults.
- Tasks: realistic, neutral rating items using non-sensitive scenarios.
- Main outcomes focus on rationale participation, self-input behavior, suggestion use, user agency/authenticity, perceived helpfulness/influence/effort, and time.
- AI generated-candidate quality is a manipulation check or explanatory secondary measure, not the main outcome.
- Qualitative feedback: short standardized open-ended responses at session end.
- Model: one selected and validated local open-weight model, unchanged across conditions.
- Development: use synthetic data until requirements and approvals are confirmed.

## Blocking decisions before preregistration

1. Confirm the primary user-outcome variable with the supervisor. Provisional candidate: item-level rationale participation (self-input and/or selected suggestions).
2. Finalize four planned contrasts and multiple-comparison approach.
3. Decide how the behavior-grounding component will be operationalized. Current scripted fictional notes do not constitute observations of the participant. Either add standardized interactive microtasks with actual participant-behavior logs, or narrow the claim to scenario-level behavior notes.
4. Verify whether five matched items per participant and cross-participant counterbalancing are sufficient, or whether more items are required after piloting.
5. Select and validate the local model/runtime.
6. Complete power analysis based on the selected primary outcome and planned contrasts.
7. Freeze a participant-facing experience questionnaire and decide which items are exploratory vs. confirmatory.
8. Finalize rater rubric, coding instructions, and reliability procedure for secondary content outcomes.
9. Confirm supervisor/institution requirements for ethics, personal-data processing, notification where applicable, consent, withdrawal, access, retention/deletion, and security.
10. Implement locked condition/item assignment; the current dropdown is development-only.
11. Protect researcher export/admin endpoints before any non-local use.
12. Complete end-to-end testing with synthetic data and a permitted feasibility pilot.

## Main threats to validity

Carryover/practice effects, item-condition confounding, model output variation, prompt drift, demand characteristics, limited coverage of participant behavior by the short prototype tasks, convenience-sample limits, rater bias, generation failures and timing error. Counterbalance order/items, freeze prompts/model config, log condition fidelity, and document deviations.
