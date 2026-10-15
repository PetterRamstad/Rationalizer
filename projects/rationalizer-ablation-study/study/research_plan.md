# Research plan (design version 0.6)

## Contribution

A reproducible prototype and a user-focused ablation study testing how four Rationalizer design components affect participant behavior and experience. It is not primarily a competition to identify the condition that produces the best AI-generated suggestions.

## Main research question

How do Rationalizer's context, self-input prioritization, guided reflection cue, and behavior-grounding components affect users' participation and experience when providing rationales for questionnaire ratings?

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

All five conditions retain the same rating scale/labels, three-candidate presentation, selected local model/settings, interaction UI, 15-second interval, self-report items and five-task bank. Each participant sees each of the five tasks once, mapped to one condition; task-to-condition assignments rotate across participants. See condition_matrix.md and task_bank_review.md.

## Primary outcome (selected definition)

Trial-level combined participation equals 1 if submitted final text is non-empty OR the participant explicitly selects at least one AI suggestion; otherwise 0. The analysis derives this outcome from the raw final-text and selection fields rather than trusting a stored flag alone.

Always report four mutually exclusive patterns: final text only with no selected suggestion (the app label is self_text_only), selected suggestions only, both, and neither. The self_text_only label does not establish unaided authorship, because final text may have been edited after suggestions appeared. Report pre-display self-input and time-to-first-character separately. Do not force participants to write before suggestions appear. Freeze this operational definition, estimand and missing-session rule in the preregistration.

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

Content-quality evaluation is optional and exploratory. If retained, rate all usable non-empty final rationales after anonymizing and shuffling them with condition/participant metadata hidden where feasible, using a fixed rubric. Because it is a single rater, no inter-rater reliability estimate is possible and evaluator bias must be acknowledged. Candidate quality is not the primary outcome.

## Statistical analysis: candidate comparison plan

Four planned contrasts: A0 versus A1, A2, A3 and A4. Report effect estimates and uncertainty intervals and use Holm adjustment for the four planned comparisons. Compare two candidates on the same complete five-trial sessions: (1) marginal logistic GEE clustered by participant with condition, item and trial-position terms; (2) paired exact McNemar tests for each A0-versus-ablation contrast, with Holm adjustment and participant-level bootstrap intervals for risk differences.

The paired method is a simpler sensitivity analysis; GEE adjusts for task and position. Inspect convergence, sparse cells/separation, effect direction and uncertainty. Do not choose whichever method gives the preferred result. Finalize missingness and the complete-session rule before confirmatory interpretation. The five repeated 1-7 experience outcomes require analyses appropriate for their scale; do not reuse the binary model.

## Power and feasibility

Use analysis/power_simulation.py to explore sample-size scenarios under varied baseline participation, meaningful effect and within-participant dependence. Defaults are illustrative, not source-derived estimates or a sample-size recommendation. The Gaussian-copula latent rho is not the observed binary ICC. Justify assumptions with relevant literature or permitted feasibility evidence; define whether the target is power per contrast, at least one detected effect, or all four. If assumptions cannot be justified in time, report sensitivity ranges rather than false precision.

## Focused literature review

Target approximately 12-15 directly relevant sources on Rationalizer, writing-suggestion influence/adoption, agency and ownership, cognitive forcing/overreliance, evaluation validity and human-AI interaction. The evidence matrix is a screening/extraction aid, not a completed literature review. Full-text review and bibliographic verification remain necessary before report claims are based on a source.

## Participant population and session

The intended population is a mixture of students and other adults, with appropriate eligibility rules and justified background measures. Each session includes participant information/consent, brief instruction, five task-rating trials, brief ratings after each trial, open-ended end-of-session feedback and debriefing. Recruitment must only start after the applicable institutional requirements are satisfied.

## Rationale-content rating

If retained, self-rate all usable non-empty final rationales after anonymizing and shuffling them and hiding condition/participant details where feasible. Freeze rubric anchors before scoring. This measure is exploratory because one rater cannot establish inter-rater reliability and evaluator bias remains possible. It must not replace user-effects outcomes or delay feasibility-critical work.

## Local model benchmark and reproducibility

Use local Ollama. Compare candidate tags llama3.2:3b and llama3.1:8b with identical synthetic cases across all five condition prompts, as described in study/model_benchmark_protocol.md. Check exact-tag availability, JSON validity, exactly-three-candidate compliance, redundancy, neutrality, prompt manipulation, grounding and latency, then manually inspect outputs. The script does not automatically select a winner. The researcher chooses and freezes the exact model tag, version and settings before collecting human data. Mock generation remains the CI default; synthetic model outputs are not study evidence.

## Ethics and privacy

Supervisor/institutional review is underway according to the researcher's report; this does not imply approval. Confirm applicable ethics and personal-data requirements, consent, withdrawal, retention/deletion, access controls and local model data flow. Continue synthetic-data testing until required decisions and approvals are in place.

## Report requirement

The professor's Week 2 presentation states an individual report based on group work of 3,000-4,000 words excluding appendices, with a focused title, contributors/Credit statement, abstract, introduction, related work, method, results, discussion, conclusion, APA references and appendices. Confirm that these exact requirements apply to the current assessment. The student must write report prose independently and document AI use/prompts according to the slide guidance.

## Deadline plan

The stated deadline is 20 November 2026. The previous 12-week target is superseded by this actual course deadline. A compressed plan is in development_roadmap.md. If approvals or recruitment make a valid human study infeasible by the deadline, consult the supervisor/instructor about an approved scope adjustment; do not bypass approval or present synthetic data as participant evidence.


## Task equivalence and qualitative coding

Task goals are documented in study/task_bank_review.md. The five fictional tasks differ in action opportunities and complexity; counterbalancing does not make them equivalent. Inspect condition-by-item and condition-by-position distributions. Use a hybrid qualitative approach beginning with the research-question-driven codebook in study/qualitative_codebook.csv and add inductive themes as needed. Preserve negative, minority and contradictory cases; do not infer influence or trust solely from selection clicks.
