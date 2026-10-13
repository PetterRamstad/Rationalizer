# Condition matrix (user-effects design version 0.6)

This is a documented experimental adaptation of the four design goals discussed by Shih et al. (2026), not a reproduction of the original software or study environment.

| Condition | Context | Behavior summary | Self-input priority | 15-second interval | User effect to examine |
|---|---|---|---|---|---|
| A0 Full | Rich context | Included | Explicit priority | Guided reflection cue | Reference profile of participation, self-input, suggestion use, user experience and time |
| A1 Reduced context | Added task context omitted; item/rating/scale remain | Included | Explicit priority | Same guided cue | Does context alter participation, self-input, suggestion use or user experience? |
| A2 No self-input priority | Rich context | Included | No explicit priority instruction; own text remains available | Same guided cue | Does explicit prioritization change user contributions, final-text continuity, agency or influence? |
| A3 No guided reflection | Rich context | Included | Explicit priority | Neutral waiting cue, same duration and writing opportunity | Does the guided reflection cue change participation or experience under a duration-matched design? |
| A4 No behavior grounding | Rich context | Omitted from prompt | Explicit priority | Same guided cue | Does grounding in actual task actions alter participation, suggestion use, final text or user experience? |

## Manipulation details

- Every participant completes five tasks, one under each condition.
- Every task begins with a short interactive, fictional usability task. The UI logs the actions taken and creates a short summary from those real prototype interaction events.
- After the task, the participant selects a 1-7 rating. The 15-second interval starts immediately when the rating is submitted.
- In A0, A1, A2 and A4 the interface presents a guided reflection cue, such as considering which actions or information influenced the rating.
- In A3 the interface presents a neutral waiting instruction and no prompt to reflect on the rating. The text field and available time are otherwise identical.
- After the same 15-second interval, the app requests generation. The local model's generation latency adds time before suggestions are displayed; record it separately.
- Self-input is optional. Participants are not forced to write to receive suggestions.
- Keep number of candidates, model version, candidate-selection UI, self-report items and the rest of the task experience the same.

## Counterbalancing

Ten Williams-style condition sequences balance each condition's serial position and each first-order directed adjacent pair over the complete sequence set. The session allocator selects least-used sequences and item rotations. Each participant sees each condition and each task once; across participants, task-to-condition pairings rotate. This is intended to reduce order and item confounds, but the actual allocation counts and protocol must be inspected before analysis.

## Primary outcome and planned contrasts

Selected primary outcome: combined participation, derived as non-empty final text OR one or more explicitly selected suggestions. Recompute it from the raw fields in analysis rather than relying on the stored convenience flag.

Report the four patterns: final text only (app label self_text_only), suggestions only, both, and neither. Final text alone is not proof of unaided authorship; report pre-display self-input separately.

Four planned contrasts: A0 vs A1, A2, A3 and A4. Compare participant-clustered logistic GEE (condition, task and trial-position terms) with paired exact McNemar sensitivity tests and participant-bootstrap risk-difference intervals. Apply Holm correction to the four tests. Freeze the incomplete-session rule before confirmatory analysis.

## Interpretation limits

- A0-A3 isolates the guided reflection cue from the length of the interval. It does not establish a general causal effect of "reflection" as a psychological process.
- A4 tests summaries generated from actions in a simplified interactive web task, not the full original Notetaker/mixed-reality implementation.
- The primary participation definition counts the final contribution. The pre-display text indicator and first-character timing separately capture attempts to self-input.
- One task per condition is a short session and makes item rotation across participants important. Five tasks per person does not itself ensure adequate statistical power.
- Model outputs are an input to the interface, not the primary outcome. Candidate quality can be described as a manipulation check only if a suitable rating protocol is established.


## Task comparability and selected analysis

Task goals and limitations are listed in study/task_bank_review.md. The task bank is not psychometrically equivalent; counterbalancing reduces but does not eliminate item-related confounding. Inspect condition-by-item and condition-by-position tables.

The exact Ollama model remains a researcher decision. Benchmark llama3.2:3b and llama3.1:8b with synthetic prompts; the benchmark does not choose the model. Power defaults are illustrative assumptions, not empirical parameter estimates.

## Interpretation safeguards

- A0-A3 estimates the guided reflection cue effect versus a duration-matched neutral wait, not reflection as a broad psychological construct.
- A4 omits the behavior summary from the generation prompt while action logging remains unchanged.
- Suggestion selection means explicit use, not necessarily endorsement or influence. An unselected candidate is not an explicit rejection.
- User-experience measures remain five project-specific, unvalidated 1-7 items.
