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
3. Confirm guided reflection cue versus neutral wait as an acceptable component ablation.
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
