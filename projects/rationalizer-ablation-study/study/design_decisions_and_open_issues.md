# Decisions and open issues (version 0.5)

## User decisions carried forward

- Main contribution: reproducible implementation and empirical evidence about effects on users.
- Primary outcome selected by the user: rationale participation.
- Five tasks per participant: one task per condition, within-participant.
- Participant population: mixture of students and other adults.
- Tasks: neutral fictional usability tasks with a short interactive activity.
- Behavioral grounding: interactive task actions are recorded and summarized for model context; A4 omits the summary from the generation prompt.
- Reflection manipulation: isolate the guided reflection cue from time by giving all conditions the same 15-second interval and same writing opportunity. A3 gets a neutral wait instruction, no guided reflection prompt.
- User-experience ratings: after each condition/task. Because there is one task per condition, ratings are collected after each trial.
- Rationale-content rater: the student will score content alone; document single-rater bias/no reliability estimate.
- Local model: Ollama with Llama, exact model name chosen later.
- Hardware reported: NVIDIA RTX 4070, 32 GB system RAM, 12 GB VRAM.
- Supervisor/ethics status: review underway, not assumed approved.
- Course deadline: 20 November 2026.
- AI-use policy: write report in own words, do not copy AI output into report, and transparently log AI tools/prompts as required by the professor.

## Completed development work evidenced in the branch (subject to tests)

- Five condition definitions and prompt manipulations.
- Optional initial explanation and separate text snapshots.
- Local Ollama adapter alongside mock and optional OpenAI-compatible local adapters.
- Server-side session record and five-trial assignment code.
- Williams-style condition-order schedules and rotated item mapping.
- Trial event and response checks against assigned condition/item/position.
- Interactive task action logs and user-experience rating fields.
- Equal-duration reflection interval with guided cue vs. neutral wait.
- Research plans, condition matrix, preregistration, and deadline roadmap.

## Open decisions before preregistration

1. Supervisor must confirm the exact primary participation definition: final text OR at least one selected suggestion, plus how incomplete trials are handled.
2. Confirm whether the five tasks/items are comparable enough and whether one per condition is acceptable.
3. Confirm guided reflection cue versus neutral wait as an acceptable component ablation. The implementation must describe A3 as a cue-versus-neutral-wait manipulation with equal duration, not as removing reflection time.
4. Confirm the interaction tasks operationalize behavioral grounding well enough for the intended claim.
5. Confirm primary statistical model, multiplicity correction, and power assumptions.
6. Choose exact Ollama Llama model tag and validate on synthetic inputs; keep the choice open until the researcher selects one.
7. Confirm whether self-rated rationale-content coding is worth the time and describe its limitations.
8. Complete applicable ethics/privacy process and any required approvals before recruitment.
9. Protect researcher export/admin routes before any non-local use.

## Important technical and scientific cautions

- The UI session assignment is server-owned, but the local prototype is not hardened. Participant codes are not authentication and should be uniquely assigned by the researcher.
- A0 vs A3 estimates the effect of a guided reflection cue against a matched neutral wait, not cognitive reflection in general.
- Five trials per participant provide limited item-level evidence; sample size and item rotations matter.
- Single-rater content scores do not estimate inter-rater reliability.
- The specific local model has not yet been evaluated, and mock outputs must not be used for research.
- Do not present code/test completion as evidence about user effects.


## Decision update: 13 October 2026 (supersedes earlier open candidates where noted)

### Selected for the current implementation

- **Primary participation:** non-empty final text OR one or more explicitly selected AI suggestions; derive from the raw fields in analysis. Retain text-only, suggestions-only, both and neither patterns, and measure pre-display self-input separately.
- **Model approach:** compare the exact Ollama tags llama3.2:3b and llama3.1:8b using synthetic prompts. The exact model is not selected by the benchmark; the researcher must review outputs and choose/freeze the tag and settings.
- **Tasks:** retain five fictional tasks, revise them to support multiple meaningful steps and explicit choices, log relevant state, and record a task-specific objective rubric separately from participant advancement. The criteria are not comparable performance scores and task condition-by-task/position confounding remains.
- **Analysis candidates:** logistic GEE with participant clusters and item/trial-position terms; paired exact McNemar sensitivity comparisons with participant-bootstrap risk-difference intervals. Apply Holm correction across A0 vs A1-A4.
- **Power:** run scenario-based simulation; baseline, effect and within-person dependence remain assumptions to justify, not settled empirical inputs.
- **User experience:** retain agency, authenticity, helpfulness, influence and mental effort as separate project-specific items.
- **Qualitative feedback:** hybrid codebook with inductive additions and explicit preservation of negative/contradictory cases.
- **Rationale content:** blind/shuffled single-rater scoring of all usable non-empty final rationales; exploratory only, no inter-rater reliability.
- **Reporting:** provide checklist, result-table templates, evidence screening and critique of the student's own writing; do not generate copy-ready report prose.

### Remaining methodological decisions before confirmatory data collection

1. Justify the A0 baseline participation rate, smallest meaningful effect and within-person dependence range, and state which power target is relevant.
2. Freeze the inclusion/exclusion and incomplete-session rule, including technical failures and interruptions, before reviewing condition-wise outcomes.
3. Select the exact Llama tag, version and generation settings after running the local synthetic benchmark; freeze prompts and tasks.
4. Finalize the repeated-measures treatment of the five ordinal/project-specific experience ratings.
5. Review whether the single-rater quality measure is worth its time cost; it is optional and exploratory.
6. Complete full-text review and APA verification for the focused 12-15-paper evidence matrix.
7. Run local end-to-end browser/session/export/resume checks. Automated CI and synthetic API tests do not replace this local check.

### Status boundaries

The current branch contains implementation and planning tools, not completed human research. No recruitment was performed here, no institutional approval is assumed, the exact Llama model remains unchosen, and no participant results exist in these changes. Synthetic tests/model benchmark outputs must never be presented as participant findings.


## Task-bank implementation update: 15 October 2026

- Revised task interfaces introduce meaningful choices for booking, library and registration; basket tasks now include a count/total inspection and a feedback judgement; the form task supports correction after validation.
- Structured task-action events retain relevant state values. Deterministic summaries are grounded in those events and state.
- The existing `task_completed` event name is retained for compatibility, but its payload explicitly records `participant_advanced: true` separately from `goal_achieved` and `goal_status`. The objective indicator is an implementation rubric, not a validated usability or competence outcome.
- The task bank remains non-equivalent. Inspect condition-by-task/position tables and review the revised tasks in feasibility work before any version freeze.
- No change has been made to the A3 manipulation. It remains a 15-second neutral wait instead of the guided cue; supervisor confirmation remains a design decision.
