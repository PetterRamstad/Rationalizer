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

## Scope to implement
1. Extend researcher admin workflow without duplicating the existing admin page.
2. Add a researcher-only participant registration/allocation workflow that uses the existing server schedule generator and does not allow arbitrary condition assignment.
3. Add session administration actions with safeguards and audit events. Do not permit editing saved participant answers or changing a started schedule.
4. Add condition-level live summaries and chart visualization from saved response events, preserving the four contribution patterns and denominators.
5. Add structured export/backup guidance and verify data consistency.
6. Expand tests for researcher routes, assignment invariants, summary calculations, and regressions.
7. Update researcher operating instructions and readiness tracker with verified implementation status.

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
