# Rationalizer Ablation Study Prototype

A research prototype inspired by Shih et al. (2026), DOI: 10.1145/3742413.3789171. This is a documented adaptation, not the original authors' implementation, prompts, or study materials.

## Purpose

The project asks how Rationalizer's design components affect users' behavior and experience. It is not primarily a contest to identify which condition generates the highest-rated AI suggestions. Main outcomes concern rationale participation, self-input behavior, suggestion adoption, final-text changes, perceived agency/authenticity/helpfulness/influence, mental effort, and time. Generated text quality is secondary and may be used as a manipulation check.

## Five conditions

- A0: full system.
- A1: reduced added task context.
- A2: no explicit instruction to prioritize participant self-input.
- A3: no enforced 15-second reflection wait before generation.
- A4: no behavioral notes.

See study/condition_matrix.md and study/user_effects_research_focus.md.

## Run locally

Requires Python 3.11 or later.
1. Create and activate a virtual environment.
2. Install the project: pip install -e .
3. Start the server: uvicorn rationalizer_app.main:app --reload
4. Open http://127.0.0.1:8000.

The mock generator is only for interface and logging tests. Never use mock outputs as study data.

## Local model configuration

The optional OpenAI-compatible chat-completions adapter can point to a local inference server. Environment variables are read at process startup; .env.example documents variables but the app does not automatically load .env. Set RATIONALIZER_GENERATOR, LLM_BASE_URL, LLM_API_KEY if needed, and LLM_MODEL in your shell before starting the app. The model/runtime is not yet selected or validated.

## Important limitations

- The condition/item selector is a researcher control. Locked participant assignment, counterbalancing, and session orchestration are not implemented. This is a development prototype, not a participant-ready study app.
- The prototype now has a short interactive task per item and derives behavior notes from participant actions logged in the interface. This is a simplified observation method, not an exact replication of the source paper's Notetaker. Have the supervisor review it and validate it in a permitted pilot.
- The participant can leave self-input and the final rationale blank. The interface measures participation and selection rather than forcing written text.
- Post-item experience questions are project-specific candidate items, not validated scales.
- Event logs include text and model inputs/outputs. Confirm data minimization, retention, access, withdrawal, and deletion before real collection.
- CSV export is unauthenticated. Bind the server to localhost only; do not deploy publicly or to a shared network.
- The real local model has not been end-to-end validated. CI passing does not establish study readiness.
- Do not recruit or collect research data until supervisor/institution confirms all applicable ethics and privacy requirements.

## Project contents

FastAPI web prototype, five-condition prompt logic, SQLite event logging, data dictionary, condition matrix, research focus, participant materials, pre-registration, analysis starter, evidence matrix, and tests.

## Required before a human study

Confirm primary user outcome, power analysis, counterbalanced assignment, item-bank equivalence, behavior-grounding operationalization, validated local model, rater rubric, survey measures, and applicable ethics/privacy requirements. Document deviations and freeze versions before data collection.
