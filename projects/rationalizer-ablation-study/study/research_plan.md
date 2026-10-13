# Research plan (design version 0.5)

## Contribution

A reproducible prototype and a user-focused ablation study testing how four Rationalizer design components affect participant behavior and experience. It is not primarily a competition to identify the condition that produces the best AI-generated suggestions.

## Main research question

How do Rationalizer's context, self-input prioritization, guided reflection, and behavior-grounding components affect users' participation and experience when providing rationales for questionnaire ratings?

## Subquestions

- RQ1: How does each component affect the probability that the participant contributes a final rationale, and the mix of self-authored text versus selected suggestions?
- RQ2: How does each component affect whether and when users write their own text, and how that text differs between the pre-display and final versions?
- RQ3: How does each component affect perceived agency, authenticity, helpfulness, influence and mental effort?
- RQ4: What do participants say in session-end open-ended answers about helpfulness, influence and problems with the interaction?

## Conditions

- A0: Full design.
- A1: Reduced additional task context.
- A2: No explicit instruction to prioritize the participant's own explanation.
- A3: No guided reflection prompt, with the same neutral 15-second wait and writing opportunity as other conditions.
- A4: Behavior summary omitted from the model prompt.

All five conditions retain the item, rating, scale labels, three candidate suggestions, local model, same interaction UI, same 15-second interval, same self-report items, and same task. See condition_matrix.md.

## Primary outcome candidate

Trial-level final rationale participation: binary 1 if final text is non-empty OR the participant explicitly selects at least one AI suggestion; otherwise 0. Also preserve component behavior in separate variables:
- any initial/pre-display self-text;
- final text present;
- number of suggestions explicitly selected;
- participation category: self-text only, suggestions only, both, neither.

The supervisor should confirm the operational definition before preregistration. Do not force initial text, as this would make participation artificially high.

## Design and assignment

Within-participant study with five tasks total, one per condition. The server assigns a five-condition sequence from a ten-sequence Williams-style set and rotates the five item-to-condition mappings across participants. Participants cannot change the assigned condition or item through the interface. The session can be resumed using the same pseudonymous code.

The design is counterbalanced rather than cryptographically secure or fully randomized: sequence/rotation selection is marginally balanced using the least-used allocation plus a stable tie-break. Keep researcher-controlled enrollment limited to unique pseudonymous codes, inspect sequence allocations, and document any duplicate or interrupted sessions. If supervisor/course expectations require a stricter randomization scheme, revise before data collection.

## Isolated reflection manipulation

All conditions have the same 15-second interval after rating submission and the same optional writing field. A0/A1/A2/A4 show a guided reflection prompt; A3 shows a neutral waiting instruction and no cue to reflect. This makes the manipulation the presence of the guided reflection cue, not the amount of time. The app still records the actual wait and model latency separately. This is an adaptation and should not be described as a pure test of the broad psychological construct of reflection.

## Behavioral grounding

Each item includes a short interactive microtask. The interface logs actual actions within this prototype and forms a succinct action summary. A0-A3 supply that summary to the local model; A4 omits it while action logging remains unchanged. This tests grounding in interaction actions within the study task, not full replication of the source paper's Notetaker/mixed-reality context.

## Outcomes

Primary: binary final rationale participation.

Secondary behavioral measures: pre-display self-text present/length, time to first character, final text present/length, participation category, selected and not-selected suggestion counts, task actions, task duration, wait duration, generation latency and total trial time.

Secondary user-reported measures (same questions after each condition/task): agency/control, perceived authenticity, helpfulness, perceived influence, mental effort. These are project-specific, unvalidated candidate items unless replaced by established cited instruments.

Secondary qualitative data: short open-ended feedback after the five-trial session.

Content-quality evaluation is exploratory only. The student plans to rate a set of anonymized, shuffled responses using a fixed rubric. Because it is a single rater, there is no inter-rater reliability estimate and potential evaluator bias must be acknowledged. Candidate quality is not the primary outcome.

## Analysis

Four planned comparisons: A0 vs A1, A2, A3, and A4. Report user-outcome effect estimates, confidence intervals, and multiplicity-adjusted p-values where inferential testing is appropriate. Because the primary outcome is binary and repeated within participant, a marginal logistic GEE or comparable repeated-measures model with participant clustering and item/order terms is a candidate analysis. Confirm the model, missing-session rule, sample-size assumptions and correction method before preregistration.

Power calculation cannot be finalized until the effect of practical interest and plausible control participation rate/within-person dependence are justified from literature or an authorized feasibility pilot. Five trials per participant does not eliminate the need for enough participants.

## Participant population and session

The intended population is a mixture of students and other adults, with appropriate eligibility rules and justified background measures. Each session includes participant information/consent, brief instruction, five task-rating trials, brief ratings after each trial, open-ended end-of-session feedback and debriefing. Recruitment must only start after the applicable institutional requirements are satisfied.

## Rationale-content rating

The student has selected self-rating. If retained, anonymize and shuffle content, hide condition labels where feasible, freeze rubric anchors before scoring, and treat ratings as exploratory. Document that a single rater limits reliability evidence. Consider excluding this measure if it distracts from the user-effects research question or cannot be completed within the deadline.

## Model and reproducibility

The selected provider for the first development stage is Ollama running locally. The specific Llama model will be chosen later. Mock generation remains the default for CI. Before piloting, select an exact installed model tag, validate output formatting and prompt compliance on synthetic inputs, record Ollama/model versions and generation settings, and freeze the configuration across all conditions.

## Ethics and privacy

Supervisor/institutional review is underway according to the researcher's report; this does not imply approval. Confirm applicable ethics and personal-data requirements, consent, withdrawal, retention/deletion, access controls and local model data flow. Continue synthetic-data testing until required decisions and approvals are in place.

## Report requirement

The professor's Week 2 presentation states an individual report based on group work of 3,000-4,000 words excluding appendices, with a focused title, contributors/Credit statement, abstract, introduction, related work, method, results, discussion, conclusion, APA references and appendices. Confirm that these exact requirements apply to the current assessment. The student must write report prose independently and document AI use/prompts according to the slide guidance.

## Deadline plan

The stated deadline is 20 November 2026. The previous 12-week target is superseded by this actual course deadline. A compressed plan is in development_roadmap.md. If approvals or recruitment make a valid human study infeasible by the deadline, consult the supervisor/instructor about an approved scope adjustment; do not bypass approval or present synthetic data as participant evidence.
