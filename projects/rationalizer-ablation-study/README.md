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

## Run locally

Requires Python 3.11 or later. Run commands from this folder.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn rationalizer_app.main:app --reload
```

Open http://127.0.0.1:8000. Use a synthetic code such as `SYNTHETIC-001` for software tests. The application stores a local SQLite database at `data/study.sqlite3`. Export synthetic test events from `http://127.0.0.1:8000/researcher/export.csv`. The local generator configuration can be inspected at `http://127.0.0.1:8000/api/model/status`.

The `.env.example` file documents configuration but is not automatically loaded. The app reads environment variables when the Python process starts.

## Use Ollama locally

The generation adapter uses Ollama's local `POST /api/chat` endpoint with non-streaming JSON output. See the [official Ollama API documentation](https://github.com/ollama/ollama/blob/main/docs/api.md). No hosted model API is needed when Ollama is configured to run locally.

First install/start Ollama and choose an installed Llama model. This project deliberately does not select the model for you yet. Check installed model names with `ollama list`, then set the exact name shown there.

PowerShell example, replacing the placeholder only after selecting the model:

```powershell
$env:RATIONALIZER_GENERATOR = "ollama"
$env:OLLAMA_BASE_URL = "http://127.0.0.1:11434"
$env:OLLAMA_MODEL = "<exact-model-name-from-ollama-list>"
uvicorn rationalizer_app.main:app --reload
```

Keep the default mock provider for automated tests and synthetic UI testing. Mock outputs are not eligible as study data. The Ollama adapter also remains marked unvalidated until a specific model/runtime has passed the synthetic test suite and supervisor/data-flow review. Do not use the prototype to collect participant data before required institutional approvals and safeguards are in place.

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
- The local model has not been chosen or validated. Do not freeze model prompts or analyze model-dependent results until it is.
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
