# Rationalizer: User-Effects Ablation Study

A local research prototype for investigating how individual components of an AI-assisted questionnaire experience affect participation and user experience. The project is inspired by Shih et al. (2026), *Rationalizer: Leveraging LLM to support user providing the rationales behind the rating of Likert scale questionnaires* ([paper DOI](https://doi.org/10.1145/3742413.3789171)).

This repository contains an adaptation for a planned ablation study. It is **not** the original authors' software, prompts, or experimental environment.

> **Status:** Local research application. The researcher has confirmed that participant contracts and official administrative work are complete. Technical validation and confirmation that the deployed questionnaire, model, prompts, task bank, and procedure match the approved study materials remain separate launch checks. A passing software test does not itself establish protocol readiness.

## Contents

- [Project overview](#project-overview)
- [Study design](#study-design)
- [How the application works](#how-the-application-works)
- [Requirements](#requirements)
- [Participant launch runbook](study/participant_launch_runbook.md)\n- [Quick start: run the application](#quick-start-run-the-application)
- [Configure and run the local LLM with Ollama](#configure-and-run-the-local-llm-with-ollama)
- [Verify the end-to-end generation pipeline](#verify-the-end-to-end-generation-pipeline)
- [Run tests](#run-tests)
- [Use the application and inspect outputs](#use-the-application-and-inspect-outputs)
- [Optional: benchmark local models](#optional-benchmark-local-models)
- [Analysis and power simulation](#analysis-and-power-simulation)
- [Configuration reference](#configuration-reference)
- [Project structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Privacy, safety, and research limitations](#privacy-safety-and-research-limitations)
- [References and project documentation](#references-and-project-documentation)

## Project overview

The application presents short, fictional web microtasks and asks participants to rate statements about their experience. Depending on the assigned condition, a local language model generates three candidate rationales using some combination of the participant's rating, questionnaire item, task context, observed task actions, and the participant's own explanation.

The main research goal is to study how design choices affect **whether and how people participate**, not simply to rank which AI-generated rationale is best.

### Main components

- **Frontend:** Browser-based task flow, rating and reflection interval, rationale suggestions, response editing, and experience questions.
- **Backend:** FastAPI application with server-controlled condition/task assignments and API validation.
- **Generation:** Mock provider for development, local Ollama integration, and an optional OpenAI-compatible local inference adapter.
- **Storage:** SQLite database storing sessions, responses, revisions, and event logs.
- **Export:** CSV event export for synthetic testing and later analysis development.
- **Analysis tools:** Analysis templates, model prompt checks, a local-model benchmark, and power-simulation scripts.

## Study design

Each participant is assigned five tasks, one per condition. The task-to-condition mapping rotates across participants and the application uses a server-controlled, Williams-style sequence allocation to balance condition order. This is a small prototype, not a hardened or fully randomized research platform.

| Condition | Component being varied |
|---|---|
| **A0** | Full design, including guided reflection |
| **A1** | Reduced added task context |
| **A2** | Removes explicit instruction to prioritize the participant's own explanation |
| **A3** | Neutral wait without the guided reflection cue |
| **A4** | Omits the behavior summary from the generation prompt |

All conditions retain the same 15-second reflection interval and opportunity to write. A3 changes the reflection cue, not the time available. This is a documented adaptation intended to isolate the cue effect, not a claim to reproduce the original paper's exact interaction.

The primary participation outcome is defined as **non-empty final text OR at least one explicitly selected suggestion**. Analysis separates four response patterns: text only, suggestions only, both, and neither. Final text alone is not treated as proof of unaided authorship.

The task bank uses fictional, non-sensitive microtasks with action logging. Task paths are not equivalent, and the task-specific completion rubrics are engineering checks rather than validated performance measures. See the task-bank review and pilot checklist before interpreting task events.

## How the application works

At a high level, the pipeline is:

1. **Start or resume a session.** The server assigns the next task and condition.
2. **Complete a fictional task.** The frontend records relevant actions for the task.
3. **Submit a rating.** The participant rates a questionnaire item.
4. **Reflection interval.** The 15-second interval gives the participant an opportunity to enter their own explanation.
5. **Generate candidate rationales.** The backend builds a condition-specific prompt and requests three suggestions from the configured provider.
6. **Display and select.** The participant can review suggestions, select or reject them, and edit their own text.
7. **Save response and feedback.** The backend records response fields and task/session events.
8. **Export and analyze.** The researcher can export event data as CSV and use the analysis tools.

The application can start generation speculatively during the reflection interval using an initially empty self-explanation. If the participant begins typing before suggestions appear, the frontend cancels/discards that result and requests generation using the participant's text after the original interval ends. If no text is entered, the pending result can be committed at the end of the interval. Only the accepted generation is recorded. This behavior is a development feature and should be checked during technical validation.

## Requirements

- Python **3.11 or newer**
- Git
- Windows PowerShell commands are used in the instructions below. On macOS/Linux, activate the virtual environment with `source .venv/bin/activate` and copy the environment template with `cp .env.example .env`.
- **For LLM generation only:** [Ollama](https://ollama.com/) installed and running locally, plus the model tag configured in `.env`.

The mock provider does not require Ollama and is useful for checking the UI and backend without waiting for model inference.

## Participant launch runbook\n\nUse [the participant launch runbook](study/participant_launch_runbook.md) for the laptop-based setup, pre-session checks, synthetic smoke test, after-session review, and stop conditions. Keep the app bound to localhost and keep the study database and exports out of Git.\n\n## Quick start: run the application

### 1. Open the project folder

From the root of the repository:

```powershell
cd projects/rationalizer-ablation-study
```

All commands below assume that the current working directory is `projects/rationalizer-ablation-study`.

### 2. Create and activate a Python virtual environment

```powershell
python -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can run the environment's Python directly as `\.venv\Scripts\python.exe` instead, or use your normal local PowerShell execution-policy approach.

### 3. Install the application and development dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### 4. Create your local configuration file

```powershell
Copy-Item .env.example .env
```

Open `.env` and keep this setting for the initial mock-provider run:

```dotenv
RATIONALIZER_GENERATOR=mock
RATIONALIZER_DB=data/study.sqlite3
```

The application loads `.env` automatically when it starts. If `.env` is missing, it falls back to `.env.example` and prints a warning explicitly stating that `.env` was not used. If neither file exists, it warns and uses process environment variables plus built-in defaults. Existing shell environment variables take precedence over values in these files.

**Keep `.env` local and do not commit it.** The repository's `.gitignore` excludes it.

### 5. Run the automated tests

```powershell
python -m pytest
```

The automated tests use mocked/fake model responses where appropriate. They do not require a live Ollama server.

### 6. Start the application

```powershell
uvicorn rationalizer_app.main:app --reload
```

Open these local URLs:

- Participant application: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Model/provider status: [http://127.0.0.1:8000/api/model/status](http://127.0.0.1:8000/api/model/status)
- Current trial cue: returned to the participant frontend after a session starts. The endpoint requires the participant code and exposes only the current assigned trial cue, not all condition definitions.
- Synthetic event CSV export: [http://127.0.0.1:8000/researcher/export.csv](http://127.0.0.1:8000/researcher/export.csv)

Keep Uvicorn bound to localhost. Researcher CSV export requires configured admin authentication, but participant codes are still not authentication for participant/session endpoints.

### 7. Try a synthetic session

Use a test code such as `SYNTHETIC-001` when prompted. Do not use real participant information during development. Complete a few tasks and verify that ratings, suggestions, selections, and saved responses behave as expected.

With the mock provider, the suggestions are intentionally generic. The status endpoint should report `"provider": "mock"` and `"ready_for_research": false`.

To stop the server, press **Ctrl+C** in the terminal running Uvicorn.

## Configure and run the local LLM with Ollama

Use this path when you want the application to call the local model instead of returning mock rationales.

### 1. Install Ollama and pull the model

Install Ollama from [ollama.com](https://ollama.com/), start it, and run:

```powershell
ollama pull llama3.2:3b
ollama list
```

Confirm that `llama3.2:3b` appears in the installed model list.

### 2. Configure `.env`

Edit the local `.env` file so it includes:

```dotenv
RATIONALIZER_GENERATOR=ollama
RATIONALIZER_DB=data/ollama-smoke.sqlite3
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:3b
```

Using a separate database path keeps synthetic Ollama tests separate from the regular development database. The exact model tag must match an installed Ollama model.

If the server is already running, stop it with **Ctrl+C** and restart it after editing `.env`. Configuration is read when the Python process starts.

### 3. Start the app

From `projects/rationalizer-ablation-study`:

```powershell
uvicorn rationalizer_app.main:app --reload
```

### 4. Verify the configured provider

Open [http://127.0.0.1:8000/api/model/status](http://127.0.0.1:8000/api/model/status). For a correctly configured Ollama instance, expect values equivalent to:

```json
{
  "provider": "ollama",
  "configured_model": "llama3.2:3b",
  "ollama_reachable": true,
  "configured_model_installed": true,
  "ready_for_synthetic_testing": true,
  "ready_for_research": false
}
```

The status endpoint checks the provider configuration and model availability. It does **not** establish that the generated rationales are sufficiently grounded, distinct, or suitable for research.

### 5. Test the actual generation pipeline

Leave Uvicorn running. Open a **second PowerShell terminal**, navigate to `projects/rationalizer-ablation-study`, and activate the same virtual environment:

```powershell
cd projects/rationalizer-ablation-study
.\.venv\Scripts\Activate.ps1
python -m analysis.ollama_smoke_test
```

Run the command from the project folder. The script creates a uniquely named synthetic session, sends a real request through the application's generation endpoint, verifies that three non-empty suggestions and the expected model metadata were returned, and checks that the generation event appears in the CSV export. It logs in automatically using `RATIONALIZER_ADMIN_USERNAME` and `RATIONALIZER_ADMIN_PASSWORD` from the local environment. The running app must also have `RATIONALIZER_ADMIN_SESSION_SECRET` configured. The script uses its own HTTP session, so signing into the dashboard in a browser is not sufficient. Restart Uvicorn after changing the admin settings.

A successful result reports `"status": "passed"`. This smoke test checks integration, output shape, model identity, and event export. It does not score rationale quality, complete a participant trial, or make the output eligible for a human study.

### 6. Test rationale quality separately

Use a few controlled, fictional prompts and inspect whether each suggestion:

- Refers to the actual questionnaire item, rating, and relevant task context.
- Uses observed behavior only when that condition includes behavior notes.
- Reflects the participant's own explanation when one is provided.
- Produces three meaningfully different candidates rather than paraphrases.
- Avoids inventing actions, experiences, or reasons not supported by the input.
- Respects the intended differences between A0-A4.

Do not treat a successful HTTP response or valid JSON as proof of prompt quality.

## Run tests

Run the automated test suite from the project directory:

```powershell
python -m pytest
```

Useful focused test commands:

```powershell
python -m pytest tests/test_config_environment.py
python -m pytest tests/test_generator_prompt.py
python -m pytest tests/test_conditions.py
python -m pytest tests/test_api.py
python -m pytest tests/test_analysis.py
```

The automated suite checks application behavior, configuration loading, condition definitions, prompts, API behavior, frontend assets, and analysis utilities. It does not replace the live Ollama smoke test.

## Use the application and inspect outputs

### Local data and exports

- Default SQLite database: `data/study.sqlite3`
- Recommended separate database for Ollama smoke testing: `data/ollama-smoke.sqlite3`
- CSV event export: available from the authenticated researcher dashboard at [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin).
- JSON backup: available from the same authenticated researcher dashboard.

Database files and exported files are local artifacts that may contain response data. Keep synthetic test data separate from any future approved research data, store exports in a protected location outside the Git repository, and keep the application bound to localhost.

### Researcher dashboard and participant registration

The researcher page is at [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin). Admin access is disabled unless all three settings are configured in the local `.env` file:

```dotenv
RATIONALIZER_ADMIN_USERNAME=study-admin
RATIONALIZER_ADMIN_PASSWORD=replace-with-a-unique-long-password
RATIONALIZER_ADMIN_SESSION_SECRET=replace-with-a-random-secret-of-at-least-32-characters
```

Generate a secret locally with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

After signing in, register a pseudonymous participant code before the session. Registration does not create a session or reveal an assignment. You can then select **Prepare schedule** to allocate and lock the existing counterbalanced five-trial schedule before the participant arrives. The participant enters that code on the participant page and starts the assigned session. If you do not prepare it in advance, the participant start route still allocates the schedule. Repeated preparation does not change an existing schedule. The researcher dashboard distinguishes registered-only, allocated, in-progress, and completed sessions.

The condition overview is calculated from the latest saved response or revision for each participant-condition-task. It displays the primary participation definition (non-empty final text OR at least one selected suggestion), the four contribution patterns, valid-response denominators, condition-level rating distributions, task-level rating summaries, and descriptive means for all five experience ratings by condition. The dashboard refreshes automatically while it is open. It is a monitoring view, not the inferential analysis.

For sessions with a technical interruption, the researcher can record one of six predefined categories (browser/device interruption, requested break, model unavailable, generation failure, interface error, or other). These issue records are included in participant event history and the admin audit log. The form has no free-text field. Use the protocol-approved process for pauses, withdrawals, and exclusions; the dashboard does not make those decisions.

The researcher can download an authenticated CSV event export or JSON backup. Both can contain participant responses and must be stored securely. Keep exported files and database backups outside the Git repository. The JSON backup includes raw event rows, pseudonymous registry records, and session schedules/progress; it is not a substitute for a tested institutional backup/retention procedure.

Use a unique local password and never commit real credentials or secrets. This dashboard uses local admin authentication but is not production-grade access control. Participant codes are not authentication for participant/session endpoints. Keep the server bound to localhost and do not expose the prototype to a network. Human data collection remains blocked until the supervisor and applicable institutional approvals are documented.

## Optional: benchmark local models

The project includes a synthetic benchmark for comparing exact Ollama tags, currently `llama3.2:3b` and `llama3.1:8b`. Pull the exact tags you intend to test and ensure Ollama is running. By default, the benchmark runs ten fixed synthetic cases per condition, across all five conditions and every requested model:

```powershell
python -m analysis.model_benchmark --models llama3.2:3b llama3.1:8b --output-prefix analysis/model_benchmark
```

The matched synthetic case bank varies ratings (2, 4, and 6), empty/short/detailed self-input, rich/limited/sparse context, and single/multiple/limited interaction evidence. It uses the same selected cases for each model and condition. Use `--cases-per-condition 2` only for a quick diagnostic; the accepted range is 1-10 and the default uses all ten.

The benchmark records JSON syntax validity separately from three-candidate schema compliance, overall median/p95 latency plus separate cold-start and warm-request latency, request failures, and per-model/per-condition exact-string distinctness summaries. Exact-string distinctness is only a surface-form diagnostic and does not establish semantic diversity.

Six output files are produced: per-call CSV, synthetic-output JSON, summary JSON, a blinded qualitative-review CSV, a candidate-level quality-check CSV, and a separate review-key CSV. The reviewer-facing file contains the input evidence, flags showing which context and behavior information was included in each condition's prompt, the three candidates, and blank scoring fields for grounding, rating consistency, self-input continuity, candidate diversity, neutrality, condition fidelity, unsupported claims, and reviewer notes. Rows are shuffled and exact model tags are replaced by neutral model codes. Keep the review-key CSV separate from reviewers until scores are complete. The candidate-level quality-check file reports first-person presence, word count, lexical evidence overlap, case-specific watch-pattern hits, and pairwise token similarity. These are diagnostics, not an automatic factuality or semantic-quality verdict. The evidence inventory and watch patterns are maintained in `analysis/benchmark_evidence_specs.json`. Follow the scoring guidance and provisional review gates in `study/model_benchmark_protocol.md`.

The benchmark does not choose a winner. Manually review the generated suggestions before deciding on a model and freezing the configuration. Benchmark results are synthetic engineering evidence, not study findings. Actual speed and memory use depend on local hardware.

## Results analysis: synthetic demo or real export

The analysis folder includes `analysis/results_report.py`, which generates a detailed Markdown report with descriptive condition summaries, the planned A0-vs-ablation contrasts, p-values, Holm-adjusted p-values, confidence intervals, and secondary rating analyses.

### Option 1: synthetic demo report

Use this to preview what a results report might look like before real participant data are available:

```powershell
python -m analysis.results_report --mode demo
```

This creates `analysis/results_demo.md` using fabricated data for 40 synthetic sessions by default. To change the synthetic sample size or seed:

```powershell
python -m analysis.results_report --mode demo --demo-n 40 --seed 20261020 --output analysis/results_demo.md
```

**The demo is for testing the reporting pipeline only.** Its apparent effects, p-values, confidence intervals, and statistical significance are simulated and must not be cited, submitted, or described as results from your two completed runs or any human-participant study. The generated report prominently labels this limitation.

### Option 2: analyse an actual application export

Export the event CSV from the researcher export endpoint, then run:

```powershell
python -m analysis.results_report --mode real --input path\to\study_events.csv
```

This creates `analysis/results_real.md`. The real mode requires an explicit input file and does not accept demo seed/sample-size arguments. It analyses the supplied data; it does not automatically establish that the data are approved, complete, eligible, or ready for confirmatory reporting. Review the validation section and resolve data-quality issues before interpreting the results.

The report includes:
- Descriptive rates and the four participation patterns.
- Candidate marginal logistic GEE clustered by participant, adjusted for condition, item, and trial position.
- Paired exact McNemar sensitivity comparisons with participant-bootstrap confidence intervals.
- Friedman omnibus tests and paired Wilcoxon comparisons for secondary 1–7 ratings.
- Holm corrections for the four planned primary contrasts and within each secondary rating measure.

The statistical approach is consistent with the current candidate analysis plan, but should be checked against the final approved/preregistered plan. Small pilot samples can produce unstable estimates or non-estimable models. Do not choose the analysis that gives the most favourable p-value.

The older `analysis/analysis_template.py` remains available for descriptive summaries and candidate inferential analyses. The power-sensitivity script below is for planning only, not for analysing observed outcomes.

## Analysis and power simulation

The analysis folder also contains power-sensitivity tooling. These tools require review before use with real study data.

Example power-simulation command:

```powershell
python -m analysis.power_simulation --sample-sizes 20 30 40 50 60 80 --baseline 0.60 --odds-ratio 1.5 --rhos 0.1 0.3 0.5 --repetitions 1000 --output analysis/power_simulation_scenarios.csv
```

The default assumptions are illustrative, not a justified sample-size recommendation. The script compares paired binary outcomes with Holm-adjusted McNemar tests under a Gaussian-copula dependence assumption. The latent `rho` is not the observed binary intraclass correlation. Justify the baseline rate, smallest effect of practical interest, and dependence assumptions before using the output for planning.

The planned analysis also considers logistic GEE adjusted for condition, task, and position, with paired sensitivity comparisons. See `study/power_simulation_protocol.md` and the analysis starter before interpreting results.

## Configuration reference

Configuration is read when the app process starts. Shell environment variables override values from `.env` and `.env.example`.

| Variable | Purpose | Default |
|---|---|---|
| `RATIONALIZER_GENERATOR` | Generation provider: `mock` or `ollama` (plus the optional compatible runtime) | `mock` |
| `RATIONALIZER_DB` | SQLite database path | `data/study.sqlite3` |
| `OLLAMA_BASE_URL` | Local Ollama endpoint | `http://127.0.0.1:11434` |
| `OLLAMA_MODEL` | Exact installed Ollama model tag | `llama3.2:3b` |
| `LLM_BASE_URL` | Optional OpenAI-compatible local inference endpoint | `http://127.0.0.1:8001/v1` |
| `LLM_API_KEY` | Optional API key for compatible local runtime | Empty |
| `LLM_MODEL` | Model name for compatible local runtime | Empty |
| `RATIONALIZER_ADMIN_USERNAME` | Optional local admin username | Disabled |
| `RATIONALIZER_ADMIN_PASSWORD` | Optional local admin password | Disabled |
| `RATIONALIZER_ADMIN_SESSION_SECRET` | Session signing secret, at least 32 characters | Disabled |

The `.env.example` template intentionally sets `RATIONALIZER_GENERATOR=mock`. Copy it to `.env` and explicitly change the provider when testing Ollama.

## Project structure

```text
rationalizer-ablation-study/
├── rationalizer_app/
│   ├── main.py              # FastAPI routes and generation/session orchestration
│   ├── config.py            # Environment loading and settings
│   ├── conditions.py        # A0-A4 condition definitions
│   ├── generator.py         # Prompt construction and provider adapters
│   ├── schemas.py           # API request/response schemas
│   ├── storage.py           # SQLite persistence and event logging
│   └── static/              # Browser application and admin frontend
├── analysis/
│   ├── ollama_smoke_test.py # Live synthetic Ollama integration check
│   ├── model_benchmark.py   # Synthetic local-model benchmark
│   ├── benchmark_quality_checks.py # Candidate-level diagnostic checks
│   ├── benchmark_evidence_specs.json # Case evidence inventory and watch patterns
│   ├── analysis_template.py # Analysis starter
│   └── power_simulation.py  # Power-sensitivity scenarios
├── study/                   # Study design, protocol, checklists, and decisions
├── tests/                   # Automated tests
├── .env.example             # Safe configuration template
├── .gitignore
├── pyproject.toml
└── README.md
```

## Troubleshooting

### The suggestions are generic

1. Open `/api/model/status` and check the `provider` field.
2. If it says `mock`, the mock generator is active by design. Check that `.env` contains `RATIONALIZER_GENERATOR=ollama`, then restart Uvicorn.
3. If the log says the app fell back to `.env.example`, create a local `.env` file. The example file defaults to mock output.
4. If it says `ollama`, check `configured_model`, `ollama_reachable`, and `configured_model_installed`.
5. Run `ollama list` and confirm the model tag matches `OLLAMA_MODEL` exactly.
6. Run `python -m analysis.ollama_smoke_test` to check the end-to-end integration.
7. If the smoke test passes but suggestions are still generic, inspect prompt inputs and candidate quality. The smoke test validates integration and format, not semantic quality.

### Ollama is not reachable

- Confirm the Ollama application/service is running.
- Check that `OLLAMA_BASE_URL` is `http://127.0.0.1:11434` unless you configured another local endpoint.
- Check that the configured model has been pulled locally.
- Restart Uvicorn after changing `.env`.

### The app appears to ignore a changed `.env`

- Stop and restart Uvicorn after changing configuration.
- Check whether the same setting is set in the current shell, because shell variables take precedence over `.env`.
- Confirm that your terminal's current directory is `projects/rationalizer-ablation-study`.
- Check the startup log for the configuration source.

### A port is already in use

Stop the existing Uvicorn process before starting another one, or deliberately choose another port and use that same URL for the status and smoke-test commands. The smoke-test script defaults to `http://127.0.0.1:8000`.

## Privacy, safety, and research limitations

- Run locally and keep the server bound to localhost. Researcher CSV export requires configured admin authentication, but participant codes are not authentication for participant/session endpoints. Do not expose the prototype to a network before the remaining security review.
- Use fictional synthetic data for development and integration testing. Do not put real participant information into synthetic tests.
- Both mock and Ollama generations are marked `study_data_eligible: false`. Do not infer research readiness from a passing smoke test.
- The project is a prototype. The task bank is non-equivalent, user-experience items may be unvalidated, the scheduler is not a hardened randomization system, and refreshes may duplicate task-action events.
- The behavior summary is based on a simplified web microtask, not a reproduction of the original paper's Notetaker/mixed-reality setting.
- Rationale content ratings can introduce evaluator bias; treat content ratings as exploratory unless a suitable rating protocol and reliability procedure are established.
- Do not start human-participant data collection until applicable institutional approval, participant materials, task-bank validation, analysis plan, and model/prompt configuration have been reviewed and finalized.

## References and project documentation

- Shih, M. T., Wu, P. Y., Chang, Y. C., Yen, G. Y.-C., & Chan, L. (2026). *Rationalizer: Leveraging LLM to support user providing the rationales behind the rating of Likert scale questionnaires*. Proceedings of the 31st International Conference on Intelligent User Interfaces, 85–105. https://doi.org/10.1145/3742413.3789171
- [Ollama API documentation](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [Project references](REFERENCES.md)
- `study/condition_matrix.md`: condition definitions
- `study/task_bank_review.md`: task bank and task-equivalence limitations
- `study/pilot_checklist.md`: pilot/technical checks
- `study/model_benchmark_protocol.md`: model benchmark protocol
- `study/power_simulation_protocol.md`: power simulation assumptions
- `study/development_roadmap.md` and `study/design_decisions_and_open_issues.md`: development status and unresolved decisions


## LLM-powered synthetic participants (exploratory)

The new `analysis.synthetic_participants` CLI runs fictional personas through a configurable questionnaire under A0–A4 using a local Ollama model. It is intended for pipeline testing and hypothesis exploration, not as a substitute for human participants or as evidence that a condition works better.

### Install and run

From `projects/rationalizer-ablation-study`:

```powershell
python -m pip install -e ".[dev]"
ollama pull qwen2.5:7b
python -m analysis.synthetic_participants --config study/synthetic_questionnaire.example.json --n 5 --seed 42
```

The example fixture now covers all five task-specific rating items (Q1-Q5) and all five post-trial experience ratings (agency, authenticity, helpfulness, influence, and effort), using the application's 1-7 scale. It also records pre-display text, final text, selected and not-selected suggestions, four contribution patterns, condition manipulation metadata, and a fixed 15-second interval. The fixture is still synthetic and illustrative, not an approved questionnaire or validated simulation of real people.

Each persona completes five trials, one per condition, with deterministic rotation so that each persona sees each of Q1-Q5 once. This is five model calls per persona. The default model can be overridden with `--model` or `SYNTHETIC_LLM_MODEL`; the Ollama URL can be overridden with `OLLAMA_BASE_URL`. Failed calls are recorded in a separate error JSON rather than fabricated as responses. Outputs are written under `outputs/synthetic/` by default.

### Create visual analysis

Use the generated response CSV path printed by the simulation:

```powershell
python -m analysis.synthetic_results --input outputs/synthetic/synthetic_responses_<run-id>.csv --output-dir outputs/synthetic/report
```

Open `outputs/synthetic/report/index.html` in a browser. The report includes:

- Task-specific rating distributions for each condition.
- Combined rationale participation rate, derived from final text or selected suggestions.
- Individual persona task-rating profiles across conditions.
- Mean task ratings and standard deviations.
- Mean values for all five post-trial experience ratings, plus a separate experience-rating chart.
- A condition-summary CSV and HTML table.

### Output interpretation and limitations

The generated records include a `synthetic` marker, persona traits, condition, item, model, and seed. The primary completion indicator is derived from non-empty final text OR at least one selected suggestion, matching the project's documented outcome definition. The synthetic output does not represent observed interaction telemetry. The simulator uses one model call to produce the fictional task rating, pre-display text, final text, selections and five experience ratings; it does not execute the actual browser flow or generate candidate suggestions through the application's real condition-specific LLM pipeline before simulating selection. Treat it as a schema/reporting and exploratory scenario generator, not an end-to-end treatment simulation. For real app-study analysis, prefer the backend event export and validate the outcome from raw final-text and selection fields.

The initial persona attributes are hand-designed hypotheses, not a representative demographic sample. A fixed persona seed reproduces persona traits but does not guarantee identical LLM outputs. Model versions, prompts, and stochastic sampling can affect results. These data are useful for exercising analysis code and examining possible behaviors, but they cannot establish realistic human behavior, estimate real-world treatment effects, or replace the existing power sensitivity analysis. Calibrate against suitable human data only when ethically approved data are available.



### Back up and export local study data

Before and after a synthetic test session, download the authenticated JSON export from the researcher dashboard. It includes event rows and registered pseudonymous codes. It is useful for portable review and reconciliation, but it does not contain the SQLite schema or replace a database backup.

For a complete local database copy, stop Uvicorn first and copy the configured SQLite file (by default `data/study.sqlite3`) to a separate protected location. Do not store backups under the repository directory, sync them to an unapproved cloud drive, or commit them to Git. Verify a backup by opening a copy, never by experimenting on the only original. Follow the storage, retention, access, and deletion procedure approved for the study before any human data are collected.
