# Preregistration template: five-condition user-effects ablation (design v0.6)

Complete and review before confirmatory participant data collection. Blank entries remain open decisions.

## Project metadata
- Study title:
- Researcher/institution:
- Protocol/version date:
- Repository commit:
- Ollama version:
- Exact model tag/revision (to be chosen):
- Prompt-template version:
- Item-bank version:
- Condition schedule version:

## Research question
How do Rationalizer's context, explicit self-input prioritization, guided reflection cue, and behavior grounding affect user participation and experience when providing questionnaire rationales?

## Primary outcome
Trial-level combined participation = 1 when final text is non-empty OR at least one AI suggestion is explicitly selected; otherwise 0. Recompute from the raw final-text and selection fields in analysis. Report four response patterns (final text only, suggestions only, both, neither); final text only does not prove unaided authorship.
- Confirmed definition:
- Unit and denominator:
- Rule for missing/incomplete trials:
- Minimum usable session rule:
- Candidate primary analysis: marginal logistic GEE with participant clustering and item/trial-position terms.
- Sensitivity analysis: paired exact McNemar contrasts for A0 vs A1-A4 on the same complete-session set, with participant-bootstrap risk-difference intervals.
- Apply Holm adjustment to the four planned condition contrasts; freeze primary/sensitivity hierarchy before collection.
- Primary model:
- Primary contrast / four planned contrasts:
- Meaningful effect of practical interest:
- Planned multiplicity adjustment:
- Power calculation inputs and result:

## Design and conditions
Within participant, five tasks total, one per condition. Ten Williams-style condition orders with rotated item-condition mapping. Every condition receives a 15-second interval. A0/A1/A2/A4 have a guided reflection prompt; A3 has a matched neutral wait. Confirm that the final design remains acceptable after supervisor review.

## Secondary outcomes
- Initial/pre-display text presence and length.
- Time to first character.
- Final-text presence and length.
- Contribution type: self text only / suggestions only / both / neither.
- Candidate selection/deselection, not-selected candidates and editing behavior.
- User-reported agency, authenticity, helpfulness, influence and effort.
- Task action summary, task duration, reflection interval, generation latency and total trial time.
- End-of-session free-text feedback.
- Exploratory self-rated content-quality scores, if retained.

Define scales, scoring, missingness and each analysis. Generated-candidate quality must not become the primary outcome.

## Sample and recruitment
- Population and eligibility:
- Recruitment channel:
- Target sample and power basis:
- Compensation:
- Stopping rule:

## Data quality and exclusions
Define incomplete sessions, duplicate codes, technical failures, model failures, invalid outputs, missing ratings, and protocol deviations before examining condition effects.

## Statistical analysis
Specify repeated-measures model, participant clustering, item/order adjustments, planned contrasts, confidence intervals, effect sizes, alpha, multiplicity adjustment, sensitivity analysis, and reporting rule.

## Qualitative analysis
Define the coding categories, whether coding is deductive/inductive, how contradictory responses will be handled, and how results will be integrated with quantitative findings.

## Ethics, privacy and consent
Record required approvals/notifications, legal basis, participant information/consent, withdrawal procedure, data minimization, local model data flow, access, retention/deletion, and security. Do not recruit until required approvals are in place.

## Reproducibility and AI use
Record code commit, model/runtime, prompt version/hash, schedule/item mappings, analysis version, exclusions/deviations, and relevant AI tools/prompts/purposes. Report only what the approved data plan and course rules permit.


## Local model benchmark
- Candidate tags: llama3.2:3b and llama3.1:8b, evaluated with synthetic cases:
- Exact selected Ollama tag/version (researcher choice):
- Generation settings and prompt version/hash:
- Freeze date:
- Synthetic benchmark output path and manual inspection decision:
