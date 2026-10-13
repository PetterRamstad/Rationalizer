# Condition matrix (design version 0.4)

This is a proposed, documented operationalization of the four design goals described by Shih et al. (2026). It is not a reproduction of the original prompts or source code.

| Condition | Manipulation | Held constant | Main user effects to examine |
|---|---|---|---|
| A0 Full Rationalizer | Rich context; behavior notes; explicit self-input prioritization; 15-second reflection wait | Same model, item/rating/scale, number of candidates, interface and outcome questions | Reference profile of participation, self-input, suggestion use, time, agency, authenticity, helpfulness, influence and effort |
| A1 Reduced context | Omit the added study/task context from the model prompt | Visible item, rating, scale labels, behavior notes, self-input instruction, wait and UI | Does reduced context change whether/how the user contributes, selects suggestions, edits their final rationale, or reports a different experience? |
| A2 No explicit self-input prioritization | Keep the participant's self-input in the prompt, but remove the explicit priority instruction | All other prompt inputs, model and UI | Does prioritizing self-input change self-expression, use of suggestions, final-text continuity, agency, or perceived influence? |
| A3 No enforced reflection wait | Request generation immediately after rating, rather than adding a 15-second wait | Visible item, rating, model, candidate count, and post-task questions | Does removing the enforced pause change early writing, self-input availability before suggestions, suggestion adoption, time, effort, or agency? Record model latency because it still delays display. |
| A4 No behavior notes | Omit behavior notes from the model prompt | Added study/task context, item, rating, scale, self-input instruction, wait and UI | Does providing behavior notes change user's writing/selection behaviors, final rationale, agency, perceived usefulness, or effort? |

## Source fidelity and limitations

The source paper describes four design goals: detailed study context with selective emphasis, grounding in observed behavior, prioritizing self-input rationales, and allowing reflection time before rationale presentation. The A0 vs. A1/A2/A3/A4 contrasts each remove one operationalized component.

The study's purpose is to estimate effects on users, not to select whichever version generates the highest-scoring text. Generated-candidate quality may be rated as a manipulation check, but user behavior and experience are the main outcomes.

A4 validity note: the prototype now records participant interactions with a short task and derives behavior notes from these event logs. This is closer to the source design goal than scripted fictional-user notes, but it is a simplified web microtask. Supervisor review and a permitted pilot must establish that the observed actions are meaningful enough for the intended claim.

## Timing and input rules

- Participants may leave self-input blank; they must not be forced to write a rationale before suggestions.
- The reflection clock begins when the participant selects a rating.
- For A0, A1, A2 and A4, the app enforces a 15-second wait before requesting generation, allowing optional self-input during the wait.
- For A3, generation is requested immediately after rating selection. Real model latency still exists and may allow typing before suggestions are displayed, but text entered after the request is not included in the model input; record the model-input snapshot and pre-display snapshot separately.
- The A0-vs-A3 contrast estimates the complete interface affordance (a protected pre-generation window for self-input versus immediate generation), not cognitive reflection in isolation. The 15 seconds also gives users additional time to write before the model receives their text.
- Store separately the self-input sent to the model and the text present immediately before suggestions are displayed.
- Suggestions are then shown with optional select/deselect behavior, followed by an editable final rationale and the same user-experience questions in all conditions.

## Analysis

Plan the four contrasts A0-A1, A0-A2, A0-A3 and A0-A4. Report estimated differences and confidence intervals for user outcomes, correct for multiple planned contrasts, and avoid a single unvalidated aggregate "component importance" score.
