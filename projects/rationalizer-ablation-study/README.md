# Rationalizer Ablation Study Prototype

A research prototype inspired by Shih et al. (2026), DOI: 10.1145/3742413.3789171. This is a documented adaptation, not the original authors' implementation, prompts, or study materials.

## Design

Five within-participant conditions:
- A0: full system.
- A1: reduced task context.
- A2: no explicit prioritization of the participant's own explanation.
- A3: no mandatory 15-second reflection interval before generation.
- A4: no behavioral notes.

See study/condition_matrix.md for operational definitions and validity risks.

## Run locally

Requires Python 3.11 or later.
1. Create and activate a virtual environment.
2. Install the project: pip install -e .
3. Start the server: uvicorn rationalizer_app.main:app --reload
4. Open http://127.0.0.1:8000.

The default mock generator is for interface and logging tests only. Never use mock output as study data.

## Local model configuration

The optional OpenAI-compatible chat-completions adapter can point to a local inference server. .env.example documents configuration values, but this project does not automatically load a .env file. Set the environment variables in your shell or development environment before starting the app. The model and runtime have not yet been selected or validated.

Confirm API compatibility, model revision, prompts, decoding configuration, and data flow before piloting. Do not send participant data to an external service before institutional approval and a documented data-flow assessment.

## Important limitations

- The condition selector is a researcher/development control. Locked counterbalanced sessions, multi-item orchestration, and authenticated researcher administration are not implemented.
- The scenario bank is a starting draft and needs piloting and item-equivalence review.
- The reflection interval occurs before generation begins, but browser timing is approximate and must be validated.
- Event logs include text and model outputs. Confirm data minimization, retention, access, and deletion before real collection.
- The CSV export endpoint has no authentication. Bind the server to localhost only; do not deploy it to a network or public host.
- The prototype has not been end-to-end validated with a real local model. Syntax and unit tests do not establish study readiness.
- Do not recruit or collect research data until the supervisor/institution confirms all applicable ethics and privacy requirements.

## Contents

FastAPI prototype, configurable five-condition prompt logic, SQLite event logging, CSV export, condition matrix, study plan, participant-material draft, data dictionary, pilot checklist, preregistration template, analysis starter, literature-review evidence matrix, and tests.

Before any human study, complete counterbalanced session assignment, scenario equivalence checks, manipulation-fidelity tests, primary outcome and power analysis, rater rubric calibration, data-protection review, and authorized feasibility piloting. See study/design_decisions_and_open_issues.md.
