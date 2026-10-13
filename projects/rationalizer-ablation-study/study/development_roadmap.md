# Development roadmap: two coordinated workstreams

## Project intention

The study asks how each of Rationalizer's four design goals affects participants' behavior and experience. It is not primarily intended to identify which condition generates the highest-rated AI rationales. The main planned effect profile covers rationale participation, self-input behavior, suggestion adoption, perceived agency/authenticity/helpfulness/influence/effort, and time.

## Workstream A: AI-assisted work

These tasks can be prepared or implemented in the repository with coding, research, analysis, and documentation support. They still need review and do not replace institutional or researcher decisions.

- [x] Create the project skeleton and initial FastAPI/browser prototype.
- [x] Define five conditions: A0 full and A1-A4 one-component ablations.
- [x] Add user-effects research focus, a draft condition matrix, data dictionary, study materials, and preregistration template.
- [x] Add optional self-input, separate model-input and pre-display text snapshots, user-experience rating fields, event logging, and a local-model adapter.
- [x] Replace fictional-user behavior notes with a prototype that summarizes actions from interactive study tasks.
- [x] Add a structured source evidence matrix and analysis starter.
- [ ] Repair and pass repository CI, including Python tests and browser JavaScript syntax checks.
- [ ] Perform end-to-end smoke tests with synthetic data and verify the event export.
- [ ] Finish the evidence review with verified source metadata and citations.
- [ ] Finalize primary outcome and planned contrasts in the protocol after supervisor feedback.
- [ ] Implement locked participant assignment, five-condition sequence counterbalancing, and item-condition rotation.
- [ ] Validate item/scenario equivalence and task-action summaries.
- [ ] Evaluate and freeze one local open-weight model/runtime on a synthetic test suite.
- [ ] Finalize the user-outcome analysis script, effect-size/CI reporting, planned multiplicity adjustment, and power-analysis code.
- [ ] Freeze prompt templates, condition-fidelity tests, app version, model configuration, and analysis plan.
- [ ] Consolidate the reproducibility package and final report template.

## Workstream B: researcher / real-world work

These tasks require decisions, contact with people, institutional input, participant interaction, or human judgement. AI can prepare drafts and analyze outputs, but cannot do these activities in your place.

- [ ] Discuss scope, research questions, behavioral-grounding tasks, and primary outcome with the supervisor.
- [ ] Confirm applicable ethics review, personal-data processing, Sikt notification if applicable, legal basis, consent, withdrawal, security, retention, and deletion requirements with the institution.
- [ ] Review and approve the scenario/task bank and participant-facing experience questions with the supervisor.
- [ ] Confirm whether the interactive microtasks sufficiently represent the paper's observed-behavior grounding goal.
- [ ] Confirm feasibility of the local model on available hardware and approve the data-flow plan.
- [ ] Arrange recruitment channels, eligibility rules, participant information/consent, and compensation if applicable.
- [ ] Identify and brief independent rationale raters; approve the rubric and disagreement procedure.
- [ ] Only after required approvals, run a small feasibility pilot and decide whether changes are needed.
- [ ] Review pilot burden, item equivalence, task interactions, model performance, logging fidelity, and user feedback.
- [ ] Confirm the final sample-size assumptions and recruitment target before the main study.
- [ ] Run the approved main study, document deviations and technical failures, and protect collected data.
- [ ] Coordinate anonymized rationale rating and complete the study-end open-ended feedback analysis.
- [ ] Discuss interpretation and limitations with the supervisor; approve the final report and permitted artifact/data sharing.

## Dependency gates

### Gate 0: scope approved
Supervisor agrees with the research question, contribution, conditions, intended participant population, and behavioral-grounding approach.

### Gate 1: protocol and data plan ready
Primary outcome, planned contrasts, sample-size strategy, task bank, measures, rater procedure, consent materials, data flow, and applicable reviews are documented. Required approvals must be complete before recruitment.

### Gate 2: technical readiness
Python tests and JavaScript syntax checks pass; all five conditions pass manipulation-fidelity checks; assignment/counterbalancing and export are validated using synthetic data; local model configuration is frozen.

### Gate 3: feasibility pilot complete
Only run if authorized. Confirm task comprehension, timing, item comparability, condition fidelity, logging, data export, perceived burden, and failure recovery. Revise protocol and approvals if needed.

### Gate 4: main study ready
Sample-size/power calculation is final, recruitment is complete enough to proceed, participant materials are approved, and the session workflow is locked. Do not begin until every required gate is satisfied.

### Gate 5: analysis and reporting
Analyze according to the frozen plan, report estimates and uncertainty, interpret user effects rather than ranking candidate text quality, document deviations, and prepare the reproducibility package.

## Current cautions

- The user-experience questions are provisional, project-specific items, not validated scales.
- The app's condition selector remains a development control until the locked session scheduler is implemented.
- Task-action summaries are a simplified observation method, not a replication of the source paper's human Notetaker or mixed-reality environment.
- The A0-vs-A3 contrast measures the protected pre-generation writing window plus delay, not cognitive reflection alone.
- The model has not yet been selected and validated.
- The GitHub Actions run previously failed on a Python syntax error; do not call CI healthy until a new run passes.
- Use synthetic data until all applicable research and personal-data requirements have been confirmed and required approvals are in place.
