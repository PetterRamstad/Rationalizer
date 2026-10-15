# Rationalizer user-effects ablation study

A local research prototype inspired by Shih et al. (2026), DOI: https://doi.org/10.1145/3742413.3789171. This is a documented adaptation, not the original authors' software, prompts, or experimental environment.

## Research purpose

The study investigates how individual Rationalizer design components affect users' behavior and experience, rather than primarily ranking AI-generated suggestions. The five user-effects conditions are defined in `study/condition_matrix.md`.

Selected primary outcome: combined participation, defined as non-empty final text OR at least one explicitly selected suggestion. Analysis derives this from raw fields and reports final-text-only, suggestions-only, both, and neither. Final text alone is not proof of independent authorship.

## Five conditions and reflection manipulation

- A0: full design, with guided reflection prompt.
- A1: reduced added task context.
- A2: no explicit instruction to prioritize the participant's own explanation.
- A3: neutral wait without the guided reflection prompt.
- A4: no behavior summary in the generation prompt.

All conditions have the same 15-second period and the same opportunity to write. A3 changes the reflection cue, not the time available. This is a documented adaptation to isolate the prompt/cue effect and does not claim to reproduce the original paper's exact reflection mechanism.

Each participant is assigned five tasks, one per condition. A server-controlled Williams-style schedule balances condition order, and an item rotation changes the condition-to-task mapping across participants. The scheduler allocates least-used sequences/rotations; it is counterbalanced allocation, not a cryptographically secure or fully randomized study platform.

The five task paths now include explicit choices and state-aware action logging. The `task_completed` event is retained as the participant-chosen transition; its payload separately records whether a documented, task-specific objective rubric was observed. These rubrics are engineering checks rather than validated performance measures, and the task bank remains non-equivalent. See `study/task_bank_review.md` and `study/pilot_checklist.md` before interpreting task events.


## Local admin dashboard

The local admin view is available at `/admin`. It is **disabled by default**. Configure these environment variables in the same PowerShell session before starting Uvicorn:

```powershell
$env:RATIONALIZER_ADMIN_USERNAME = "study-admin"
$env:RATIONALIZER_ADMIN_PASSWORD = "choose-a-unique-long-password"
$env:RATIONALIZER_ADMIN_SESSION_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
uvicorn rationalizer_app.main:app --reload
```

Open `http://127.0.0.1:8000/admin` and sign in. The dashboard lists participant codes, session progress, saved-response counts, task-completion events, activity timestamps, the assigned condition/task schedule, latest saved responses, and raw event history. It is an inspection view: there are no admin endpoints or controls to edit participants' answers, ratings, task interactions or task-completion events.

The only destructive admin action is **resetting a test account**. It is restricted on the server to codes beginning with `SYNTHETIC-`, `SYNTH-`, `TEST-` or `DEMO-`; the UI's confirmation phrase is also checked by the API. Reset removes that code's session and events so the test can start from the beginning. A separate `admin_audit` table records the admin username, target code, time, event count and reset action, and survives the reset. Admin actions cannot reset accounts without one of those explicit prefixes.

Admin settings are read only from environment variables; no password or secret is checked into the repository. Use a randomly generated session secret of at least 32 characters. This is a **local development safeguard, not production-grade authentication**: run only on localhost, do not expose the unauthenticated CSV export or admin view to a network, and do not use resets or test accounts for approved human-participant data. Keep admin access disabled during any participant data collection.

## Participant navigation and response revisions

Participants can correct a rating during the original 15-second reflection interval. A correction cancels/discards any speculative generation that used the previous rating and starts a fresh one if the participant has not begun typing. The 15-second interval does not restart. Rating controls lock when the interval ends and suggestions are about to be shown.

After saving a task, participants can navigate to a previous saved task to review and correct their own rating, explanation, suggestion selections, or experience ratings. The task UI, recorded task actions, and task-completion status are read-only on a revisited task. Saving a correction creates a new `response_revision` event linked to the prior response rather than replacing its history. The session's progress counter does not move backwards, and the analysis loader selects the latest response/revision for each assigned task while the export retains the full history. Leaving an unfinished current task asks for confirmation; its already logged interaction events are retained.

These flexibility features make the prototype more forgiving, but do not silently remove research-quality concerns: participants revising their own responses after seeing suggestions should be described in the protocol and the revision events should be reviewed during data-quality checks.

## Run locally

Requires Python 3.11 or later. Run commands from this folder.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn rationalizer_app.main:app --reload
```

Open http://127.0.0.1:8000. Use a synthetic code such as `SYNTHETIC-001` for software tests. The application stores a local SQLite database at `data/study.sqlite3`. Export synthetic test events from `http://127.0.0.1:8000/researcher/export.csv`. The local generator configuration can be inspected at `http://127.0.0.1:8000/api/model/status`.

Configuration files are loaded automatically when the app starts. The app prefers `.env`; if it is missing, it loads `.env.example` and prints a warning that `.env` was not used. If neither file exists, it warns and uses existing process environment variables plus built-in defaults. Existing shell environment variables take precedence over values in either file. Copy `.env.example` to `.env` and change `RATIONALIZER_GENERATOR=mock` to `RATIONALIZER_GENERATOR=ollama` when you want to test the local Ollama model. The fallback template deliberately keeps `mock` as the safe default.

## Use Ollama locally

The Ollama adapter calls the local `POST /api/chat` endpoint with non-streaming JSON output. See the [official Ollama API documentation](https://github.com/ollama/ollama/blob/main/docs/api.md). No hosted model API is needed when Ollama is configured locally.

The selected tag for the next synthetic integration test is **`llama3.2:3b`**, based on the uploaded synthetic benchmark. The benchmark showed valid JSON and exactly three non-empty candidates on all 25 calls, with 15.1-second median and 19.9-second p95 latency. This is an engineering selection for the next test, not a claim that its rationale content is superior or that it is ready for research. The application's provider still defaults to `mock`.

### 1. Install and verify the exact model

Run in PowerShell:

```powershell
ollama pull llama3.2:3b
ollama list
```

Check that the installed tag is exactly `llama3.2:3b`.

### 2. Start the app with an isolated synthetic-test database

Stop any existing Uvicorn process first. From this project directory, activate the existing virtual environment, then run:

```powershell
$env:RATIONALIZER_GENERATOR = "ollama"
$env:OLLAMA_BASE_URL = "http://127.0.0.1:11434"
$env:OLLAMA_MODEL = "llama3.2:3b"
$env:RATIONALIZER_DB = "data/ollama-smoke.sqlite3"
uvicorn rationalizer_app.main:app --reload
```

This uses a separate SQLite file so that this check does not mix with your earlier mock test runs. These settings apply only to this PowerShell session. Keep the server bound to localhost.

### Speculative generation during the 15-second interval

After a participant submits a rating, the app starts a speculative generation with an empty initial explanation while the existing 15-second interval runs. The suggestions remain hidden and the generation event is not exported yet. If the participant starts typing before the suggestions are displayed, the app cancels/discards that speculative result and waits until the original 15-second interval ends; it then requests a new generation using the participant's text. If no text is entered, the completed speculative result is committed and displayed once the interval ends. Only the accepted generation is recorded as a `generation` event.

The cancellation controls keep in-flight and completed-but-uncommitted generations separate, so an abandoned speculative result cannot later be committed. This prototype uses in-process generation state and should run as a single Uvicorn worker during local testing. This behavior is still a development prototype; keep the provider mock by default unless explicitly testing Ollama with synthetic data, and keep research readiness disabled.

Check [the model status endpoint](http://127.0.0.1:8000/api/model/status). It should report `provider: ollama`, `configured_model: llama3.2:3b`, `configured_model_installed: true`, `ready_for_synthetic_testing: true`, and `ready_for_research: false`.

### 3. Run the live synthetic integration test

Open a second PowerShell terminal, go to this project directory, activate the virtual environment, and run:

```powershell
python -m analysis.ollama_smoke_test
```

The script creates a uniquely named `SYNTHETIC-OLLAMA-...` session, uses the server-assigned first condition/item, makes one real generation request through `/api/generate`, verifies three non-empty suggestions and exact model metadata, then checks that the corresponding generation event appears in CSV export. It does not complete a trial or collect participant responses. A successful run prints JSON with `status: passed`, the model, latency, rationale count and export verification.

The script intentionally fails if the provider, model tag, status flags, output shape or exported event do not match expectations. Diagnose those failures before proceeding; it does not silently fall back to mock output.

### CI and safety checks

Automated tests use a fake HTTP response to verify the Ollama request contract without needing a live daemon or GPU. CI still defaults to mock for application tests. The live smoke test is a separate local check, and both mock and Ollama outputs remain marked `study_data_eligible: false`. Do not use participant data, enable human-data collection, or infer research readiness from this synthetic check.

## Current technical scope

- FastAPI application, browser interaction flow, SQLite event logging and CSV export.
- Server-owned five-trial session, fixed assignment of condition/task, resume support, and checks that reject events/responses for the wrong assigned trial.
- Counterbalanced sequence orders and rotated task mapping.
- Interactive, non-sensitive microtasks whose actual UI actions are summarized as behavior notes in conditions that use behavior grounding.
- Same-duration 15-second interval in each condition; guided cue is omitted only in A3.
- Separate recording for text sent to the model, text immediately before suggestions become visible, final text, selections, self-report, and times.
- Optional Ollama adapter and alternative OpenAI-compatible local runtime adapter.
- User-effects research plan, source evidence matrix, participant-material draft, data dictionary, preregistration, analysis starter, development roadmap and AI-use log template.

## Known limitations and study readiness gates

- The session scheduler is a small local prototype, not a hardened research platform. Participant codes are not authentication; the export route has no authentication. Keep it bound to localhost and do not deploy to a shared network.
- A participant can resume a partially completed session, but browser refresh during a trial can duplicate task-action events. Review this in technical validation.
- The behavior summary is based on a simplified web microtask, not a reproduction of Rationalizer's original Notetaker/mixed-reality setting.
- User-experience questions are project-specific and unvalidated unless replaced by suitable cited measures.
- The researcher plans to rate rationale content alone; that introduces potential evaluator bias. Treat content ratings as exploratory and document the lack of inter-rater reliability.
- The selected exact tag `llama3.2:3b` passed one local synthetic smoke test, but the model and prompts are not frozen or validated for research. Do not analyze model-dependent results until the research configuration and output quality checks are formally reviewed.
- Power analysis, final item-bank validation, institutional approval requirements, main study, participant analysis and final report are not complete.

See `study/development_roadmap.md` and `study/design_decisions_and_open_issues.md` for the next steps and current deadline plan.


## Synthetic Ollama model benchmark

The exact Llama tag is a researcher decision. Compare the exact tags llama3.2:3b and llama3.1:8b locally using identical synthetic prompts across all five conditions. Start Ollama and install the tags to be tested, then run:

    python -m analysis.model_benchmark --models llama3.2:3b llama3.1:8b --cases-per-condition 2 --output-prefix analysis/model_benchmark

The script records JSON validity, exactly-three-candidate compliance, normalized candidate distinctness, failures and latency. It does not select a winner. Manually inspect grounding, neutrality, redundancy and manipulation fidelity before choosing and freezing the exact tag/settings. The reported hardware is RTX 4070/12 GB VRAM/32 GB RAM; measure actual memory/latency on your machine. Benchmark outputs are synthetic engineering checks, not study evidence. See study/model_benchmark_protocol.md.

## Power sensitivity and analysis

Example scenario run:

    python -m analysis.power_simulation --sample-sizes 20 30 40 50 60 80 --baseline 0.60 --odds-ratio 1.5 --rhos 0.1 0.3 0.5 --repetitions 1000 --output analysis/power_simulation_scenarios.csv

These default assumptions are illustrative only. The script compares paired binary outcomes with Holm-adjusted McNemar tests under a Gaussian-copula dependence assumption; latent rho is not the observed binary ICC. Justify baseline, smallest effect of practical interest and dependence before using this for sample-size planning. The analysis module also compares candidate logistic GEE adjusted for condition/task/position with the paired sensitivity analysis. See study/power_simulation_protocol.md.

Task goals and task-equivalence limitations are documented in study/task_bank_review.md. Hybrid qualitative coding is supported by study/qualitative_codebook.csv. Report structure/analysis checks remain a checklist; all final report prose must be written independently under the professor's instruction.
