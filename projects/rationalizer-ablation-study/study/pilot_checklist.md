# Pilot and technical validation checklist

## Software-only validation with synthetic data

- [ ] Unit tests pass in a clean environment.
- [ ] Prompts are versioned and each condition changes only its intended feature.
- [ ] A1 removes added context but retains item, scale, rating, behavior notes, and participant input.
- [ ] A2 retains participant input but changes only the explicit priority instruction.
- [ ] A3 has no required wait and starts generation after initial response; other conditions enforce the delay.
- [ ] A4 omits behavior notes and retains other inputs.
- [ ] Generation timeout, malformed output, failure, and retry behavior are logged and tested.
- [ ] Initial/final text, candidate interactions, and timestamps are logged.
- [ ] Export parses into an event-level table without loss.
- [ ] Local model/runtime and revision can be reproduced.
- [ ] No real participant data are used.

## Before an authorized human pilot

- [ ] Matched non-identical item bank reviewed for clarity/equivalence.
- [ ] Participant schedule counterbalances condition order and item assignment.
- [ ] Participant cannot change condition after assignment.
- [ ] Primary outcome, planned contrasts, exclusions, and power assumptions are specified.
- [ ] Rationale-quality rubric has anchors; raters have calibration examples.
- [ ] Data flows, legal basis, information sheet, consent, security, retention, withdrawal, and approval requirements are confirmed.
- [ ] Required approvals/notifications are complete before recruitment.

## Feasibility pilot

Only when authorized, use a small feasibility pilot (for example, 4-6 people) to assess comprehension, timing, item equivalence, manipulation fidelity, logs, usability, and generation failures. Do not automatically pool pilot responses with the main sample or use the pilot to claim efficacy.
