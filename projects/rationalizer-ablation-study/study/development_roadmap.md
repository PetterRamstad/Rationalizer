# Development roadmap and project status

Deadline provided by the researcher: **20 November 2026**. This replaces the previous generic 12-week target. The actual feasible sample and data-collection schedule depend on supervisor review, institutional requirements, recruitment, and the power calculation.

## Study focus

Estimate how each Rationalizer component affects **participant behavior and experience**, with final rationale participation as the selected primary-outcome candidate. AI suggestion quality is not the primary result.

## Workstream A: AI-assisted implementation and preparation

- [x] Create the web app/backend, generation adapter and event log.
- [x] Define the five conditions and document the user-effects research question.
- [x] Add optional initial text, pre-display/final snapshots, suggestion selection events and experience ratings.
- [x] Add interactive task-action logging for behavior grounding.
- [x] Add the local Ollama API adapter without selecting a specific model.
- [x] Implement server-side session storage, five-trial assignment and resume support.
- [x] Implement ten Williams-style condition orders and rotated item mapping.
- [x] Lock trial condition/item/position against event and response requests.
- [x] Isolate reflection cue: same 15-second wait and same writing opportunity in all conditions; neutral cue in A3.
- [x] Update data dictionary, research plan, condition matrix and preregistration template.
- [ ] Commit the final implementation/docs and verify fresh CI on that commit.
- [ ] Complete a local end-to-end synthetic session with all five trials and check CSV export.
- [x] Add a local model-status endpoint that checks Ollama reachability and whether the configured model tag is installed; it does not claim research readiness.
- [ ] Choose a specific local Llama model and run a synthetic format/manipulation test suite.
- [ ] Finalize primary-outcome definition, model, power calculation and multiplicity approach after supervisor review.
- [ ] Complete item/task equivalence review and test resume/duplicate-session behavior.
- [ ] Finalize single-rater content rubric only if it is worth retaining as exploratory evidence.
- [ ] Add AI-use log and final-report checklist.
- [ ] Freeze code, model, prompts, item bank and analysis script before participant collection.

## Workstream B: researcher / external interactions

- [ ] Discuss RQ, primary participation definition, reflection cue manipulation, and task-grounding design with supervisor.
- [ ] Confirm whether existing review underway covers this precise protocol and data path; do not assume approval.
- [ ] Confirm recruitment feasibility, sample eligibility, participant information/consent, data retention and withdrawal procedures.
- [ ] Confirm the appropriate power-analysis assumptions and what to do if the deadline prevents a sufficiently powered study.
- [ ] Select exact Llama model after checking local hardware and output quality. Hardware reported: RTX 4070, 12 GB VRAM, 32 GB RAM.
- [ ] Review/approve task scenarios, user-experience questions and item rotations.
- [ ] If approved, run a feasibility pilot and document comprehension, timing, task actions, burden and technical failures.
- [ ] Revisit power, protocol and app changes after the permitted pilot.
- [ ] Recruit and run the main study only if the approved timeline and data requirements allow it.
- [ ] Complete end-of-session qualitative coding and self-rate anonymized response content only if retained in the finalized plan.
- [ ] Interpret results against the RQ and literature; discuss limits and societal/ethical implications.
- [ ] Write and revise the individual report personally, following the professor's AI-use instructions.

## Deadline-focused schedule (provisional)

### 13-17 October: lock the question and check feasibility
AI tasks: finalize session scheduler, test suite, Ollama adapter, condition spec, outcome data schema and report/AI-use templates.
Researcher tasks: urgent supervisor discussion on primary outcome, five-task within-person design, matched reflection manipulation, behavior-grounding tasks, and review/approval status.

### 18-24 October: protocol freeze and technical validation
AI tasks: complete code fixes, run tests, validate schedule balance, run synthetic five-trial sessions and export, provide analysis/power template.
Researcher tasks: confirm primary definition and missing-data rules, check recruitment availability, choose whether self-rated content scoring stays, and confirm model choice timing. Go/no-go discussion if approval/recruitment cannot fit the deadline.

### 25-31 October: approved feasibility pilot, if permitted
AI tasks: support pilot logging, data checks and revisions.
Researcher tasks: only if authorized, conduct a small feasibility pilot, review results, and document whether protocol changes require updated approval. Do not skip pilot merely to keep schedule.

### 1-7 November: study start decision
AI tasks: lock versioned software/prompts and prepare analysis scripts.
Researcher tasks: confirm sample-size calculation and recruitment feasibility. Begin main data collection only if required approvals and safeguards are in place.

### 8-14 November: data collection, if approved
AI tasks: monitor synthetic/approved data integrity, prepare export and analysis, do not interpret incomplete data as final.
Researcher tasks: run sessions, document failures and deviations, protect data, and complete any single-rater scoring.

### 15-18 November: analysis and report drafting
AI tasks: help validate analysis outputs, produce descriptive tables/figures, critique the user's draft and point out methodological/reporting gaps within course policy.
Researcher tasks: review results, make interpretations, discuss limitations with supervisor, and write the report in their own words.

### 19-20 November: final checks and submission
AI tasks: checklist-based review for missing sections, citation metadata and reproducibility artifacts.
Researcher tasks: final independent editing, confirm the current report limit/rules, AI-use transparency, appendices and submission.

## Stop/go caveat

This timeline is very tight. Review is underway, but no approval is assumed. If institutional approval, a meaningful sample or valid data collection cannot be completed in time, consult the supervisor/instructor immediately about an acceptable adjustment to scope or assessment. Do not collect data without required approval or treat synthetic test data as participant evidence.

## Professor presentation mapping

The intended work sequence maps to the Week 2 presentation: finalize research question; identify and synthesize key literature; specify the method/experiment; collect/observe data; analyze; interpret; report. The report plan should confirm the stated 3,000-4,000 words excluding appendices, individual-report requirement, listed sections, APA references, and AI transparency rules against the current course instructions.
