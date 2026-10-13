# Research plan (design version 0.3)

## Contribution and scope

The primary contribution is a reproducible, configurable web-based research artifact for studying LLM-generated rationale suggestions. A human study evaluates four component manipulations. Findings concern these operationalizations, not every rationale-generation system. This is a documented adaptation of Rationalizer, not a reproduction of original code or prompts.

## Main research question

How do context richness, explicit prioritization of a participant's own explanation, a pre-generation reflection interval, and behavioral notes affect generated-rationale quality and participants' experience of AI-assisted rationale writing?

## Subquestions

- RQ1: Does rich task context improve human-rated relevance of generated candidates?
- RQ2: Does explicit self-input prioritization improve fit between suggestions and participants' initial explanations?
- RQ3: Does a 15-second pre-generation delay change rationale quality, suggestion uptake, or perceived agency compared with immediate generation?
- RQ4: Do behavior notes improve specificity, relevance, and evidence grounding?
- Exploratory: How do participants describe helpful, unwanted, or influential suggestions?

## Conditions

A0 full; A1 reduced context; A2 no explicit self-input priority; A3 no mandatory reflection; A4 no behavior notes. No traditional questionnaire baseline or model comparison is included.

## Design and counterbalancing

Use within-participant design only if a sufficient bank of matched, non-identical items and a counterbalanced schedule can be prepared. Each participant sees a different item per condition. Counterbalance order and item mapping, and exclude a practice item. The current condition selector is not randomization; implement and validate a locked schedule before recruitment. Reconsider the design if item/order confounds cannot be controlled.

## Outcomes

Outcome families are rationale quality, authenticity/influence, agency/control, usability/helpfulness, suggestion adoption, and time/effort. Choose one primary outcome and one primary contrast before power analysis. A candidate is blinded human-rated relevance/justification of generated candidates, but one planned contrast must be chosen or multiplicity handled.

- Quality: blinded ratings of specificity, justification, clarity, and relevance, using explicit 0-2 anchors; score generated candidates separately from participant-authored text.
- Authenticity/influence: retain pre-AI text, final text, and selection/editing events. Semantic overlap is descriptive, not proof of causation.
- Agency/helpfulness/usability: standardized questions; use and cite established measures where suitable, label project-specific items unvalidated.
- Adoption: candidate-level selection/deselection and timestamps; non-selection is not necessarily an explicit rejection.
- Time/effort: initial response time, required delay, generation latency, first suggestion interaction, and total item time.
- Qualitative: short fixed open-ended questions at session end; no interviews are planned.

## Participants and sample size

A mixture of students and other adults is intended. Define eligibility, recruitment, language proficiency, and compensation. Record only justified background variables such as prior AI writing tool use and survey experience. Use power analysis based on primary outcome, smallest meaningful effect, within-person correlation, planned contrast, alpha, and power. Do not set N just to fit the timeline.

## Analysis and raters

Consider mixed-effects models appropriate to outcome scale, including participant and item effects when appropriate. Report effect sizes, confidence intervals, assumptions, missing-data handling, exclusions, and multiplicity correction. Do not treat candidates from one participant as independent participants. Use at least two blinded independent raters where feasible; calibrate and freeze the rubric, report agreement, and document adjudication.

## Validity and ethics

Threats include carryover, practice effects, item-condition confounding, stochastic output, prompt drift, demand characteristics, convenience-sample limits, rater bias, model failures, and timing error. Counterbalance order, freeze model/prompt config, use matched items, and log deviations. Build and test with synthetic data until approvals and data-handling decisions are settled. Consult the supervisor/institution about ethics, personal data, Sikt notification if applicable, legal basis, consent, withdrawal, minimization, access, retention/deletion, security, and model data flows. Local hosting alone does not establish compliance.

## Provisional 12-week plan

Weeks 1-2: literature and scope. Weeks 3-4: protocol, item bank, counterbalancing, and approval preparation. Weeks 5-6: implementation. Week 7: technical and condition-fidelity testing. Week 8: authorized feasibility pilot if permitted. Weeks 9-10: main study only if approvals, recruitment, and power plan are ready. Week 11: analysis. Week 12: report/reproducibility. Extend rather than bypass review or quality gates.
