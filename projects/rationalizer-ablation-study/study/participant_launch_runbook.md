# Participant launch runbook

This runbook covers the local laptop workflow for the Rationalizer User-Effects Ablation Study. It is an operational checklist, not a substitute for the approved study protocol. The researcher has stated that participant contracts and official administrative work are complete; this document does not reopen those tasks.

## Selected implementation configuration

- Provider: Ollama.
- Configured model tag: `llama3.2:3b`.
- Session recovery: preserve saved progress and resume the same participant session.
- Data: local SQLite at `data/study.sqlite3`; do not reset or overwrite participant records.
- Study materials: researcher reports that supervisor-approved materials are final. Confirm the deployed item bank and wording match those materials during the local smoke test.
- Analysis: keep the existing candidate analysis plan provisional until the supervisor's primary/sensitivity, incomplete-session, and missing-data decisions are documented.

## Before the first participant

- [ ] Verify the deployed participant-facing materials and questionnaire match the supervisor-approved final versions.
- [ ] Confirm Ollama is selected and `llama3.2:3b` is the exact installed model tag. Do not use the mock provider for participant sessions.
- [ ] Confirm the application is bound to localhost and the laptop is not exposing the app to the local network.
- [ ] Confirm the configured SQLite database path and make a backup before the first session. Preserve existing participant records.
- [ ] Confirm the researcher dashboard login works and export access is available.
- [ ] Complete one full five-trial synthetic session, including ratings, task actions, rationale generation, suggestion selection, final text, and end-of-session feedback.
- [ ] Verify the synthetic participant appears in the dashboard and its events can be exported.
- [ ] Verify a second synthetic participant gets a separate session and that refresh/resume returns to the same participant's progress.
- [ ] Verify the model failure path: unavailable model or invalid response must show an error and must not silently save mock output as participant data.
- [ ] Remove synthetic records from the working study database only after confirming they are synthetic and after making a backup. Do not reset or delete real participant records.
- [ ] Record the code commit, model tag, configuration, database location, and smoke-test outcome in the researcher’s local session log.

## Start the application

Run commands from `projects/rationalizer-ablation-study`.

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Edit `.env` and configure the selected local provider. For Ollama:

```dotenv
RATIONALIZER_GENERATOR=ollama
RATIONALIZER_DB=data/study.sqlite3
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2:3b
```

Start Ollama and verify the exact model tag is installed:

```powershell
ollama list
```

Configure researcher dashboard credentials locally. Use a unique password and a session secret of at least 32 characters. Do not commit `.env`.

Start FastAPI:

```powershell
uvicorn rationalizer_app.main:app --host 127.0.0.1 --port 8000
```

Open:

- Participant app: http://127.0.0.1:8000
- Researcher dashboard: http://127.0.0.1:8000/admin
- Provider status: http://127.0.0.1:8000/api/model/status

Keep the terminal open. Stop the server with Ctrl+C.

## After each participant

- [ ] Confirm the session reached the intended completion state.
- [ ] Check the researcher dashboard for the participant code and expected five trials.
- [ ] Check that the event sequence includes task events, ratings, generation, saved response, and session feedback as applicable.
- [ ] Record technical deviations separately from participant responses.
- [ ] Do not edit raw database records to fix participant answers. Use the app's revision workflow where appropriate.
- [ ] Back up the database to a researcher-controlled location covered by the approved data plan.
- [ ] Keep the database, exports, and backups out of Git and out of shared cloud folders unless that storage is part of the approved plan.

## Stop and investigate if

- The provider status reports mock, unavailable, or an unexpected model.
- A generation or save fails and the participant cannot continue according to the approved procedure.
- The app assigns an unexpected task or condition, repeats a completed trial, or shows future assignments.
- The dashboard and event export disagree about session completion.
- The database cannot be opened, backed up, or written.
- A participant asks to withdraw or a protocol deviation occurs. Follow the approved withdrawal/deviation procedure rather than improvising in the app.

## Technical launch record

Keep this record outside the repository if it contains participant codes or operational data:

- Date and local session identifier:
- Git commit:
- Python version:
- Provider and exact model tag:
- Database path:
- Pre-session backup verified:
- Five-trial synthetic smoke test:
- Dashboard and export verified:
- Issues/deviations:
- Researcher initials:

## Readiness interpretation

A passing software test confirms only the tested technical behavior. It does not establish that the selected questionnaire, model, prompts, task materials, or analysis plan are approved or frozen. Use the exact approved materials and study procedures for participant sessions.
