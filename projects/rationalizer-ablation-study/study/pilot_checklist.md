# Pilot and technical validation checklist

## Software-only validation with synthetic data

- [ ] Python unit and API tests pass in a clean environment.
- [ ] Browser JavaScript passes a syntax check.
- [ ] Each condition is tested to verify only the intended prompt feature changes.
- [ ] A1 omits extra task context while retaining item, rating, scale, participant input and behavior note.
- [ ] A2 retains self-input but removes explicit priority language.
- [ ] A3 requests generation immediately after rating selection; other conditions impose the 15-second wait.
- [ ] A4 omits the derived behavior summary from the generation prompt, while still recording task events.
- [ ] Task actions are logged in order and summarized from real interactions with the prototype, not scripted fictional-user behavior.
- [ ] Model-input text and text present immediately before suggestion display are recorded separately.
- [ ] Initial input is optional and empty input does not block suggestion generation.
- [ ] Selection/deselection, final text, post-item user-effect ratings, wait time, generation latency and total time are logged.
- [ ] Generation timeout, invalid output, failed event logging and retry behavior are handled and recorded.
- [ ] Exported events can be parsed and summarized without losing condition or item labels.
- [ ] The local model/runtime and revision are logged.
- [ ] No real participant data are used during software testing.

## Design checks before authorized human piloting

- [ ] Supervisor reviews whether the five small interactive tasks are appropriate and comparable.
- [ ] The tasks do not ask for personal or sensitive information.
- [ ] Each task is clear and supplies observable interaction opportunities without prescribing which actions must be taken.
- [ ] Condition order and item mapping are counterbalanced across participants.
- [ ] Participant assignment is locked; participants cannot manually change conditions.
- [ ] Primary user outcome, planned contrasts, exclusions and power assumptions are specified.
- [ ] Post-item questions and their scales are reviewed; distinguish skipped from not-applicable responses.
- [ ] Rationale-quality rubric has scoring anchors and raters have calibration examples.
- [ ] Data flows, legal basis, participant information, consent, security, retention, withdrawal, and required approvals are confirmed.
- [ ] Required review/notification steps are complete before recruitment.

## Feasibility pilot

Only when authorized, use a small feasibility pilot (for example, 4-6 participants) to assess comprehension, task equivalence, timing, whether the mini-tasks produce meaningful behavior traces, condition fidelity, prompt inputs, logging, perceived burden, and system failures. Do not automatically pool pilot responses with the main sample or use the pilot to claim efficacy. Document changes and decide whether those changes require an updated protocol or approval.
