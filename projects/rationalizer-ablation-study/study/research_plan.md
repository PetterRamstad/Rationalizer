# Research plan (design version 0.4)

## Contribution and scope

The main contribution is a reproducible, configurable research artifact and an ablation study of Rationalizer's individual design goals. The central question is how each component affects **users' behavior and experience**, rather than which condition produces the highest-scoring AI-generated rationales. This is a documented adaptation of Shih et al. (2026), not a reproduction of the original code or prompts.

## Source-grounded motivation

Shih et al. (2026) propose four design goals: detailed context with selective emphasis, grounding rationales in observed behavior, prioritizing self-input rationales, and allowing reflection time before rationale presentation. Their original evaluation compared the combined Rationalizer system against a traditional questionnaire. They examined response rates, response timing/duration, self-input behavior and text production, as well as rationale content. The paper's limitations identify the failure to isolate individual components as an open research direction, including effects on response rates, rationale quality, scaffolding, agency, and autonomy.

The proposed study addresses this gap by comparing the full system with four single-component ablations and tracking how users respond to each variant.

## Main research question

How does removing each of Rationalizer's four design components affect users' rationale-writing behavior, use of self-input and AI suggestions, perceived agency/authenticity, effort, and overall experience?

## Research subquestions

- RQ1: How does each ablation affect the likelihood that a participant contributes any rationale, and whether the contribution is self-written, selected from suggestions, or both?
- RQ2: How does each ablation affect when users begin typing, the amount of self-input available before suggestions appear, the final text, and how users select or ignore suggestions?
- RQ3: How does each ablation affect perceived agency, authenticity, helpfulness, influence, and mental effort?
- RQ4: How do participants explain in open-ended responses why suggestions helped, were ignored, or seemed to influence their expression?
- Secondary: Do generated candidates follow the assigned condition prompts and provide a sufficiently distinct manipulation for interpreting user outcomes?

## Five conditions

- A0: Full Rationalizer.
- A1: Reduced task context, while keeping the visible rating item, scale, behavior notes, and self-input unchanged.
- A2: Participant self-input remains available, but the explicit prompt instruction to prioritize it is removed.
- A3: No enforced 15-second reflection wait before generation. Suggestions are requested immediately; generation latency remains and must be measured.
- A4: Behavioral notes are omitted while other specified prompt inputs remain unchanged.

The intended causal contrasts are A0 versus A1, A0 versus A2, A0 versus A3, and A0 versus A4. Additional baselines and model comparisons are out of scope for this version.

## Outcome hierarchy

The primary focus is user effects. A provisional primary behavioral candidate is **item-level rationale participation**: whether the participant supplies any rationale by the end of an item (self-written text, selected suggestions, or both). This is closely aligned with the user-behavior outcomes in the source paper. The supervisor and researcher must confirm or replace this primary outcome before power analysis and preregistration.

Secondary behavioral outcomes: self-input initiation and length; time to first character; text present before suggestions; selected, deselected, and not-selected candidates; final-text length and change; total time; actual wait and model latency.

Secondary self-report outcomes: agency/control, authenticity, helpfulness, perceived influence, and mental effort, measured using the same brief questions after each condition/item. Treat study-specific items as unvalidated unless an established measure is adopted and cited.

Secondary content outcomes: blinded coding of participant-authored/final rationales and descriptive comparison of pre-suggestion versus final text. Generated candidate quality is only a manipulation check/context variable, not the primary outcome or the basis for component ranking.

## Design

Within-participant five-condition design. Use matched, non-identical items, with item-condition mapping and condition order counterbalanced across participants. Each participant should encounter all five conditions and each item only once; across participants, rotate which item is paired with each condition so item effects are not confounded with condition. Implement a locked schedule before human data collection. A researcher-controlled condition dropdown is a development tool, not a valid participant assignment system.

The current implementation allows optional self-input. The reflection period begins after the participant selects a rating. In A0/A1/A2/A4, the participant can type during the enforced wait before generation starts. In A3, generation is requested immediately; the actual generation latency still gives some time before suggestions are visible. Record the text sent to the model separately from the text present immediately before suggestions are displayed.

## Behavioral grounding in the prototype

The app now includes a short interactive task before the rating. Task action events are logged and converted into a summary of the participant's actual interactions with the prototype (for example, what information was opened, which controls were used, and whether form validation was triggered). This note is included in A0-A3 generation context and omitted for A4, while the interaction events remain available for user-behavior analysis across all conditions.

This operationalizes behavior grounding with direct interaction traces, but it is a simplified web microtask rather than the original paper's Notetaker observing a mixed-reality task. Review the tasks with the supervisor and test them in a permitted feasibility pilot. If the task interactions do not provide meaningful behavior differences, revise the tasks or narrow the claim.

## Analysis strategy

For each of the four planned ablation contrasts, estimate condition differences on user-focused outcomes. Report effects and confidence intervals, with a pre-specified correction for multiple contrasts. Use models suited to the outcome scale: for example, mixed-effects logistic regression for rationale participation, mixed-effects models for continuous outcomes, and suitable ordinal models for single-item Likert outcomes where feasible. Include participant and item effects when supported by the design and data.

Do not treat multiple candidate suggestions from one participant as independent user observations. Do not reduce all outcomes to one "best component" score unless a composite is justified and pre-registered. Present an effect profile, since features can have different benefits and costs.

Power analysis must use the confirmed primary outcome, practically meaningful effect, repeated-measures dependence, planned contrasts, significance threshold, power target, and plausible incomplete-session rate. The study must not be sized simply to fit the 12-week plan.

## Human rating and qualitative analysis

Use independent raters blinded to condition where feasible. Freeze the rubric, calibrate on separate examples, estimate inter-rater agreement, and document adjudication. Rationale quality is a secondary content outcome, not a proxy for user agency or the primary definition of component effectiveness.

Collect brief standardized open-ended responses at the end of the participant session. Develop a coding framework around helpfulness, perceived influence, control/ownership, self-expression, effort, and reasons for accepting or not selecting suggestions.

## Model and artifact

Use one selected local open-weight model in every condition. Freeze and log its revision, runtime, prompts, and decoding parameters. Validate condition fidelity on synthetic cases. Mock output is for software tests only, never human-study data.

## Ethics and privacy

Continue synthetic-data development until supervisor/institutional requirements are clear and all required approvals and safeguards are in place. Confirm whether ethics review, personal-data notification, Sikt notification where applicable, and other procedures are required. Define legal basis, consent, withdrawal, data minimization, local model data flow, access, retention/deletion, and security. Local hosting alone does not establish compliance.

## Provisional 12-week plan

Weeks 1-2: fix CI, review literature, and confirm research questions. Weeks 3-4: resolve primary outcome, behavioral-grounding approach, item bank, counterbalancing, protocol, and approvals preparation. Weeks 5-6: implement the locked participant workflow, user-outcome measures, logging, and local-model adapter. Week 7: synthetic integration and condition-fidelity tests. Week 8: authorized feasibility pilot if permitted. Weeks 9-10: main study only if approvals, recruitment, and power plan are ready. Week 11: analysis. Week 12: report and reproducibility package. Extend the timeline rather than bypass review or quality gates.
