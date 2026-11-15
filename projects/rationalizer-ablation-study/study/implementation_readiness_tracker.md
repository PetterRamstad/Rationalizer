# Implementation and human-study readiness tracker

Status reviewed: 2026-11-03
Branch: `main`

## Researcher-selected implementation configuration (2026-11-03)

- [x] Researcher reports supervisor-approved study materials are final; implementation must preserve the current study design and verify deployed materials against the approved versions.
- [x] Selected provider: Ollama.
- [x] Selected model tag: `llama3.2:3b` (configuration choice; local availability and benchmark still unverified).
- [x] Incomplete sessions: preserve progress and resume.
- [x] Data handling: local SQLite; preserve existing participant records.
- [x] Analysis decisions: remain pending supervisor confirmation; do not infer or freeze the primary/sensitivity plan.
- [ ] Verify selected model is installed and run the synthetic model benchmark on the study laptop.
- [ ] Run complete automated suite and five-trial browser workflow against the implementation commit.

This document tracks implementation work separately from approvals. It is not an approval to recruit or collect human data.

- Supervisor-facing synthesis: [supervisor_review_report.md](supervisor_review_report.md), version 0.1, prepared 2026-11-02.

## Phase 1. Lock the research design

- [x] Confirm the repository's current primary outcome definition: final text is non-empty OR at least one suggestion is explicitly selected.
- [x] Preserve four contribution patterns: final text only, suggestions only, both, neither.
- [x] Preserve four planned contrasts: A0 vs A1, A2, A3, A4.
- [x] Document A3 as a duration-matched neutral wait, not a broad test of the psychological construct of reflection.
- [ ] Supervisor confirms estimand, primary analysis, incomplete-session rule, and whether the five project-specific ratings remain secondary outcomes.
- [x] Researcher reports supervisor-approved questionnaire and response materials are final.
- [ ] Verify the participant-facing item bank and response labels deployed in the app match the approved materials. The current synthetic JSON is a demonstration placeholder, not the study questionnaire.
- [ ] Confirm whether the study uses a single task-rating item per microtask and the exact mapping from each task to the questionnaire.

**Stop condition:** do not claim the design is frozen until supervisor decisions are documented.

## Phase 2. Synthetic simulation

- [x] Align synthetic item rating validation with the application's 1-7 scale.
- [x] Require all five condition contexts for every synthetic item.
- [x] Reject duplicate item IDs and duplicate rationale-option IDs.
- [x] Reject unknown selected rationale IDs and duplicate selections.
- [x] Require the reported participation flag to match non-empty text or selected suggestions.
- [x] Give the model descriptions of the synthetic persona traits instead of relying on unlabeled numbers alone.
- [x] Expand the synthetic fixture to Q1-Q5 and all five post-trial experience ratings on the application's 1-7 scale, with task instructions, rationale options, and explicitly fictional action summaries.
- [x] Add tests for the five-trial per-person schedule, task/condition rotation, four contribution patterns, all experience ratings, and condition-specific prompt inputs using a mocked client.
- [ ] Replace/confirm exact questionnaire wording, rationale options, and prompt manipulations with the supervisor before using this fixture for any interpretation.
- [ ] Run the updated test suite locally and inspect a fresh simulation's errors, condition coverage, response patterns, and experience-rating outputs.

**Important:** generated personas are not a substitute for participants and do not validate causal hypotheses.

## Phase 3. Application end-to-end validation

- [x] GitHub Actions run #400 on implementation commit `6906d7dc45e6a2c7d7758d2a4b014ac88f00aff1`: `pytest -q` passed with **93 passed, 1 warning**.
- [x] GitHub Actions run #400 passed the JavaScript syntax step for both `rationalizer_app/static/js/app.js` and `rationalizer_app/static/js/admin.js`. The only subsequent branch commit changed README documentation.
- [ ] Manually test a complete five-trial session in a clean browser using synthetic test codes only.
- [ ] Verify one task per condition, task-condition rotation, sequence assignment, no condition leakage in participant UI, and the 15-second interval in all conditions.
- [ ] Verify task-goal logging separately from participant advancement.
- [ ] Verify pre-display text, model-input snapshot, final text, candidate selection/deselection, condition-specific prompt inputs, and timing fields.
- [ ] Verify refresh/resume, duplicate submission rejection, missing/invalid input, and incomplete-session behavior.
- [ ] Verify model timeout, unavailable model, malformed JSON, invalid candidate count, and retry/failure states.
- [ ] Verify exports reconcile with event logs and that the A4 prompt omits behavior summary while action logging remains available.
- [x] Require configured admin authentication for `/researcher/export.csv`; add tests for unauthenticated rejection and authenticated export.
- [x] User reports the full test suite passes after the export-auth change (local command/output not attached; record commit-specific test evidence before release).
- [x] Public session start/read/save responses now mask future task IDs and condition codes; the server retains the full schedule and reveals each next trial only when it becomes current.
- [x] Added API regression tests for future assignment concealment and current-trial reveal after saving.
- [x] User reports the full test suite passes after the schedule-response change.
- [ ] Manually verify refresh/resume and navigation in a browser using synthetic test codes.
- [x] Added authenticated researcher participant registration with duplicate-code protection and a separate registry containing pseudonymous codes only.
- [x] Added researcher schedule preparation using the existing Williams-style sequence and task rotation. Preparation only works for registered codes, allocates once, and logs the action.
- [x] Participant overview distinguishes registered-only, allocated, in-progress, and completed records; registered-only participant details are inspectable.
- [x] Added automatically refreshing researcher summaries for primary participation, four contribution patterns, condition-level rating distributions, task-level rating summaries, and five experience ratings by condition, with valid n values.
- [x] Added authenticated JSON backup export alongside the existing authenticated CSV event export, plus local backup instructions.
- [x] Narrowed `/api/conditions` to return only the current participant trial's reflection duration and cue. The previous endpoint exposed all five conditions' manipulation metadata.
- [x] Added researcher-only technical interruption logging with predefined categories and no free-text notes. Each event is retained in the event history and admin audit log.
- [ ] Define the approved process for pauses, withdrawals, protocol deviations, and session exclusion. The software does not decide whether a participant should be excluded or whether a session should be restarted.
- [ ] Security review remains required: participant codes are pseudonymous identifiers, not authentication for participant/session endpoints. Keep the prototype bound to localhost until reviewed.
- [ ] Manually verify the researcher page and full five-trial participant flow in the intended local browser environment.

## Phase 4. Local model benchmark and freeze

- [ ] Confirm hardware and local runtime available to the researcher.
- [x] Run the same fixed synthetic cases for both candidate models across all five condition prompts in three full independent repeats on 2026-11-02: 300 requests total (2 models × 5 conditions × 10 cases × 3 repeats).
- [x] Record exact requested model tags, prompt version, generation settings, latency, JSON/schema validity, candidate-level diagnostics, and static prompt-manipulation checks for all three repeats. All 300 requests returned valid JSON and exactly three non-empty candidates, with zero recorded request failures; all nine static prompt checks passed in each repeat.
- [ ] Record and verify the exact Ollama runtime version, model digests/quantization, prompt hash, and hardware/runtime provenance required for a frozen study configuration.
- [ ] Manually review a blinded/randomized sample of outputs with the prewritten rubric. The three review sheets exist, but their scoring fields remain blank.
- [ ] Researcher and supervisor select and freeze one exact model tag/settings before human data collection.
- [ ] Confirm local data flow, logs, cache behavior, and whether any service outside the local machine receives participant content.

Do not choose a model based only on the condition pattern it produces.

## Phase 5. Outcomes, missing data, and analysis

- [x] Existing analysis code documents the combined primary outcome and four contribution patterns.
- [x] Existing plan identifies participant-clustered logistic GEE and paired exact McNemar with participant-bootstrap risk-difference intervals as candidate primary/sensitivity analyses.
- [ ] Supervisor confirms which analysis is primary and which is sensitivity analysis.
- [ ] Define a complete-session rule, withdrawal handling, technical failures, duplicate codes, missing ratings, model failures, and protocol deviations before examining human outcomes.
- [ ] Justify target sample size and power/sensitivity assumptions, including the target across four planned contrasts and multiplicity correction.
- [ ] Verify analysis on known synthetic fixtures, including sparse outcomes and convergence failures.
- [ ] Ensure the report labels all demo/synthetic outputs prominently and never treats them as empirical findings.
- [ ] Decide whether single-rater rationale-content scoring is retained as exploratory; if so, freeze the rubric before scoring and acknowledge no inter-rater reliability.

## Phase 6. Ethics, privacy, and participant materials

- [x] A draft of participant information and consent checklist exists in `study/human_study_materials.md`.
- [ ] Supervisor confirms which institutional ethics and personal-data procedures apply and records the decision.
- [ ] Complete the required institutional/Sikt process if applicable, and wait for required approval/assessment before recruitment or data collection.
- [ ] Finalize participant information, consent format, researcher/supervisor contact details, duration, risks, data fields, lawful basis, access, retention/deletion, withdrawal, and complaints/rights information.
- [ ] Confirm data controller, storage location, access permissions, backup and deletion procedures, and handling of withdrawal after pseudonymization.
- [ ] Review local model processing, logs, prompt snapshots, exports, and third-party/network access.
- [ ] Confirm the approved lawful basis, retention/deletion period, participant withdrawal handling, access controls, and whether an institutional privacy assessment/notification is required.
- [ ] Resolve export-route authentication and local-hosting/security concerns.
- [ ] Keep direct identifiers out of study logs; verify pseudonymous codes are unique and that any code-to-identity key, if one exists, is stored separately under an approved plan.
- [ ] Record the approval/assessment reference and approved protocol version in the repository without committing sensitive personal information.

Draft documents are not legal advice or institutional approval.

## Phase 7. Authorized feasibility pilot

Only start after the applicable authorization and supervisor sign-off are documented.

- [ ] Use the approved pilot protocol and eligible pilot participants.
- [ ] Check task instructions, usability, burden, timing, reflection cue, model latency, errors, and comprehension.
- [ ] Inspect data completeness and condition fidelity, not treatment-effect significance.
- [ ] Record protocol deviations and decisions.
- [ ] Ask whether any change requires updated institutional review before proceeding.
- [ ] Decide whether pilot data are excluded from the main analysis or included under a pre-approved rule.

## Phase 8. Freeze and go/no-go

- [ ] Freeze and record code commit, questionnaire/item bank, task bank, conditions, prompts, model/settings, assignment scheme, analysis, exclusions, missing-data rules, participant materials, and data plan.
- [ ] Run the full automated test suite and manual five-trial checklist on the frozen commit.
- [ ] Supervisor confirms the final go/no-go checklist.
- [ ] Verify required approval is effective and covers the exact protocol/materials.
- [ ] If any required item is unresolved, do not recruit.

## Phase 9. Main data collection

Only after a documented go decision.

- [ ] Use only the approved recruitment method, participant information, consent, tasks, model, and frozen application.
- [ ] Monitor technical quality and safety without changing conditions in response to emerging outcome patterns.
- [ ] Keep human data separate from synthetic demo outputs and never put identifiable or sensitive participant data in Git.
- [ ] Log failures/deviations and apply the pre-specified exclusion and missing-data rules.
- [ ] If a material protocol change becomes necessary, pause and seek supervisor/institutional guidance before continuing.

## Phase 10. Analysis and reporting

- [ ] Validate exports and reconcile raw event data with derived outcomes.
- [ ] Apply frozen inclusion/exclusion and missing-data rules before inferential comparisons.
- [ ] Report sample flow, missingness, deviations, condition/task/order balance, effect estimates, confidence intervals, adjusted p-values, and model diagnostics.
- [ ] Keep synthetic benchmark/simulation outputs separate from human study data and never use them as human-effect evidence.
- [ ] Report all four planned contrasts and avoid selective reporting.
- [ ] Separate observed human results, synthetic pipeline demonstrations, and interpretation.
- [ ] Discuss non-equivalent tasks, project-specific unvalidated ratings, limited generalizability, local-model dependence, and limits of behavioral proxies.
- [ ] Follow course requirements for independent writing and disclosure of AI assistance.

## Current stop points requiring researcher/supervisor input

1. **Exact questionnaire:** the repo contains multiple candidate user-experience questions and a placeholder synthetic questionnaire. I cannot safely infer which exact wording and item-to-task mapping the supervisor intends.
2. **Primary analysis and sample size:** the existing plan lists candidate methods but does not yet freeze the estimand, complete-session rule, or justified power assumptions.
3. **Institutional review and privacy:** repository notes say review is underway, not approved. Only the researcher/supervisor/institution can confirm requirements and authorization.
4. **Manual model-quality review and configuration freeze:** three full synthetic benchmark repeats are now complete (300 requests). The blinded qualitative-review sheets remain unscored, and the exact runtime provenance/model configuration still needs review and supervisor approval.
5. **End-to-end browser/security checks:** these require running the app in the intended environment and confirming whether it is truly local-only; code review alone is insufficient.

**Current status: NOT READY FOR HUMAN RECRUITMENT OR DATA COLLECTION.** This is a readiness finding, not a claim that the project cannot become ready.