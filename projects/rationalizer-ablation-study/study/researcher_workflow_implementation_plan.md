# Researcher workflow completion plan

Branch: `feature/researcher-dashboard-completion`
Base: `main`

## Existing implementation found
- FastAPI application and local SQLite event/session storage.
- Five-trial Williams-style condition schedule and task rotation.
- Participant future-schedule masking.
- Admin authentication, participant overview/detail, event history, audit history, and test-account reset.
- Authenticated researcher CSV export.
- Synthetic simulation, model benchmark, and readiness documentation.

## Implemented in this branch
- Researcher-only registration of unique pseudonymous participant codes, with audit trail.
- Optional researcher preparation of a participant schedule using the existing Williams-style condition order and task rotation. A schedule is allocated once and cannot be changed by preparing again.
- Participant overview states for registered, allocated, in-progress, and complete.
- Read-only registered-only participant detail, trial details, response details, and event history.
- Protected condition summary endpoint and an automatically refreshed admin view for participation, four contribution patterns, condition rating distributions, task-level ratings, and the five experience ratings by condition.
- Authenticated CSV and JSON data exports, plus local backup instructions.
- Participant condition endpoint now exposes only the current trial's reflection duration and cue, rather than all condition manipulations.
- Researcher-only technical issue logging with fixed categories, no free-text notes, event-history record, and admin audit entry.
- Tests added for registration, preparation/locking, assignment masking, condition summaries, task-level ratings, JSON export, technical issue logging, and current-condition cue exposure.

## Remaining implementation and validation
1. [x] Automated validation: GitHub Actions run #400 on implementation commit `6906d7dc45e6a2c7d7758d2a4b014ac88f00aff1` passed `pytest -q` (**93 passed, 1 warning**) and both browser JavaScript syntax checks. The latest branch commit after this run is documentation-only.
2. [ ] Manually test registration, preparation, participant start/resume, all five trials, detail view, dashboard refresh, and both exports in a clean local browser using synthetic codes.
3. [ ] Confirm whether the predefined technical issue categories match the final approved protocol. Pause, withdrawal, deviation, and exclusion decisions still require a supervisor-approved protocol and are not automated.
4. Review participant endpoint authentication and keep the service local-only until the security model is approved.
5. Complete external study gates listed below. Software completion is not human-study approval.

## Required safeguards
- Local-only operation; no public deployment.
- Researcher routes require admin authentication.
- Participant code is pseudonymous but is not treated as authentication.
- Existing participant-facing routes remain blinded to future assignments.
- Existing session assignment and response history are preserved.
- Do not reset or delete non-test participant records.
- No participant data collection is initiated by this implementation work.
- Human-study readiness remains false until supervisor, ethics/privacy, protocol, model review, and pilot gates are satisfied.

## Validation
- Run the project's Python test suite, lint/static checks, and JavaScript syntax checks where available.
- Test with synthetic/test-prefixed participant IDs only.
- Verify exports and dashboard summaries against known event fixtures.
- Report exact commands and results; do not claim a check passed unless it was executed.

## Stop conditions
Stop and report if:
- Repository changes conflict with unexpected concurrent changes.
- A required tool cannot read/write the needed files or branch.
- Existing tests fail and the failure cannot be diagnosed safely.
- The requested feature would require changing the approved study design or exposing participant data.
- The environment cannot execute validation needed to substantiate readiness.

## External gates, not software tasks
- Supervisor approval of estimand, assignment, sample size, questionnaire, missing-data rules, and analysis.
- Determine and complete required ethics/privacy review.
- Approve participant materials and recruitment.
- Freeze model, prompts, and settings after quality review.
- Run approved feasibility pilot and freeze protocol before main collection.
