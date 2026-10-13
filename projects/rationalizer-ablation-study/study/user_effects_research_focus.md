# Research focus: effects of Rationalizer components on users

## Core intention

This project is an ablation study of Rationalizer's design goals. It is **not primarily an experiment to find which condition produces the best AI-generated suggestions**. The main target is to estimate how each design component changes what users do, write, select, perceive, and experience when providing rationales for Likert ratings.

The intended contribution is evidence about the component-level effects of an LLM-supported questionnaire interaction, including possible benefits and costs for participation, user agency, authenticity, workload, and expression.

## Grounding in the supplied paper

Shih et al. (2026) identify four design goals:
1. Incorporate detailed study context with selective emphasis.
2. Ground rationales in observed behaviors.
3. Prioritize self-input rationales.
4. Allow reflection time before rationale presentation.

The paper's original evaluation compared the combined Rationalizer system against a traditional questionnaire, and measured user behavior such as rationale response rate, response timing and duration, text production, as well as rationale content. Its limitations explicitly note that the combined design does not isolate the causal contribution or interaction of individual elements and propose ablations to identify how elements influence response rates, rationale quality, scaffolding, agency, and autonomy.

This project focuses on that component-level gap. The study must not turn into a contest where the winning condition is simply the one whose generated suggestions receive the highest quality scores.

Reference: Shih, M. T., Wu, P. Y., Chang, Y. C., Yen, G. Y.-C., & Chan, L. (2026). Rationalizer: Leveraging LLM to support user providing the rationales behind the rating of Likert scale questionnaires. Proceedings of the 31st International Conference on Intelligent User Interfaces, 85-105. https://doi.org/10.1145/3742413.3789171

## Main research question

How does removing each of Rationalizer's four design components affect users' rationale-writing behavior, use of self-input and AI suggestions, perceived agency, authenticity, workload, and experience?

## User-focused outcomes

### Main behavioral outcomes

- Rationale participation: whether a participant provides any rationale for an item by the end of the item, and the type of contribution (self-input, selected suggestion, or both).
- Self-input behavior: whether participants start typing, time to first character, text length before suggestions are displayed, and the amount of self-input retained or changed in the final rationale.
- Suggestion interaction: how many candidates are selected, deselected, or left unused, and whether the participant edits the final explanation after suggestions appear.
- Time and effort: task completion time, time to first input, the actual delay before suggestions are displayed, and generation latency.

### User-reported outcomes

Collect short, consistently worded post-item ratings across all conditions:
- Perceived agency/control over the final explanation.
- Perceived authenticity: whether the final explanation reflects the participant's own view.
- Perceived helpfulness for articulating their own reasoning.
- Perceived influence: whether suggestions changed how they expressed or thought about their rating.
- Perceived mental effort.

These draft items are study-specific and should not be described as validated psychometric scales unless an established measure is selected and cited. The item bank and measures should be piloted.

### Content outcomes (secondary)

- Human-coded changes between pre-suggestion and final participant text.
- Human-coded quality of participant-authored/final rationales, using a frozen rubric.
- Brief open-ended feedback explaining why suggestions were useful, ignored, adopted, or felt influential.

### AI output measures (not primary outcomes)

Suggestion relevance, specificity, format validity, and adherence to condition prompts may be scored as manipulation checks or used to interpret mechanisms. Do not use generated-candidate quality as the primary criterion for which component "matters." Do not rank components using only suggestion-quality scores.

## How to estimate component effects

Compare A0 (full system) with each single-component ablation: A1, A2, A3, and A4. Report condition differences for each user-focused outcome with uncertainty intervals and effect sizes. Correct for multiple planned contrasts.

Interpret the four contrasts as an **effect profile**, not one universal importance score. A component could increase rationale participation while also increasing perceived influence or mental effort. Whether that trade-off is desirable requires interpretation, not an automatic ranking.

## Important measurement principles

- Allow participants to leave initial self-input blank. Requiring everyone to write before suggestions would make rationale participation artificially high and undermine measurement of whether users spontaneously provide rationales.
- Capture the text immediately before suggestions are displayed and the final text afterward. Also record what self-input was actually sent to the model, since generation latency and the reflection condition may make these differ.
- Record explicit candidate selections and deselections. An unchecked suggestion is "not selected", not necessarily an explicit rejection.
- Text similarity alone does not prove causal influence or loss of agency. Use it as descriptive evidence alongside self-report and blinded coding.
- Keep content-quality ratings separate from participant-reported agency, authenticity, helpfulness, influence, and effort.
- A 15-second wait is a design affordance, not proof that a participant reflected cognitively. Record actual times and describe the manipulation accurately.

## Behavioral-grounding operationalization

The prototype now includes a short interactive microtask for each of the five fictional usability scenarios. Task actions (for example, opening policy information, inspecting availability, selecting a pickup location, or clicking a basket button) are logged, and a behavior summary is composed from the actions that the participant actually performed in this interface. When behavioral grounding is enabled, this summary is passed into generation; in A4 the task actions are still recorded for outcome analysis but the summary is omitted from the generation prompt.

This is closer to the source paper's goal of grounding suggestions in observed behavior than using a scripted note about an imaginary user. It is still a controlled, simplified interaction, not an exact reproduction of the original paper's Notetaker observing a mixed-reality task. The supervisor should review the task design and the pilot should establish that tasks are clear, fair, and capable of eliciting meaningful behavior. Avoid claiming that a click-based microtask captures all relevant user behavior.