# Rationalizer Ablation Study: Supervisor Review Report

**Study:** Rationalizer ablation study  
**Course/project:** ACIT4080  
**Prepared for:** Supervisor review  
**Prepared by:** Petter K. Ramstad  
**Report date:** 2 November 2026  
**Document status:** Working draft for review, version 0.1  
**Repository:** `PetterRamstad/ACIT4080`  
**Branch reviewed:** `feature/researcher-dashboard-completion`  
**Repository snapshot:** `bd2d5fc1931b37fb1e5c5a1cb29d4650a7478bf1`

> **Decision requested:** Review the proposed study design, outcome and analysis plan, participant materials, privacy and ethics route, model-selection evidence, and remaining application checks. This report is not an ethics approval, preregistration, or authorization to recruit or collect human-participant data.

## 1. Executive summary

The Rationalizer ablation-study prototype and its synthetic engineering tests have progressed substantially. The five experimental conditions, trial-level participation outcome, task and condition assignment logic, researcher dashboard, event exports, and local-model benchmarking are documented in the repository. Three full synthetic benchmark repeats were completed on 2 November 2026, covering both candidate models, all five conditions, and ten fixed fictional cases per condition. Across the 300 model requests, the saved summaries report valid JSON and exactly three non-empty candidates for every request, with no recorded request failures. All nine static prompt-manipulation checks passed in each repeat.

However, successful synthetic tests do not establish that the study is ready for participants. The manual qualitative review of generated candidates has not been completed, no model has been selected and frozen, key design and analysis decisions remain open, participant materials are still drafts, institutional privacy and ethics requirements have not been confirmed in the repository, and manual end-to-end and security checks remain outstanding.

**Current recommendation: NO-GO for recruitment or human data collection.** Continue with synthetic testing and supervisor review. A feasibility pilot should only begin after the applicable institutional requirements and approvals have been confirmed and documented. The repository tracker has not yet been updated to reflect the three completed full benchmark runs; this report records that newer evidence and recommends correcting the tracker.

This status is based on the repository snapshot named above. It does not rule out approvals or decisions that may exist outside the repository. The researcher and supervisor should add documentary references if those have since been obtained.

## 2. Study purpose and relationship to the source paper

The project examines how selected Rationalizer design components affect participant behaviour and experience when people provide explanations for Likert-scale ratings. The underlying source paper presents Rationalizer as an LLM-supported questionnaire approach intended to help participants articulate reasons alongside ratings, without requiring a full conversational interview. Its evaluation involved 32 participants and reported increases in the proportion of rated items accompanied by rationales, sustained willingness to provide self-input, longer self-input explanations over the study, and higher rationale justification and relevance than a traditional questionnaire with open-ended fields (Shih et al., 2026).

The current project should be described as a focused ablation study inspired by that system, not as a direct replication of the source paper's evaluation. The implementation uses five fictional web microtasks, a local LLM, and five interface/prompt conditions. Its behaviour summary is derived from logged actions in these simplified tasks. It does not reproduce the source paper's original application context or establish that the original study's findings will generalize to this prototype.

### 2.1 Main research question

How do Rationalizer's context, self-input prioritization, guided reflection cue, and behaviour-grounding components affect users' participation and experience when providing rationales for questionnaire ratings?

The current research plan identifies four subquestions concerning: (1) whether participants contribute a rationale and the mix of text and selected suggestions; (2) whether and when participants write their own text; (3) perceived agency, authenticity, helpfulness, influence, and mental effort; and (4) participants' end-of-session feedback (Ramstad, 2026h).

## 3. Proposed study design

### 3.1 Conditions

The planned design has five conditions. Each ablation removes or changes one component relative to A0.

| Condition | Intended manipulation | What remains available |
|---|---|---|
| A0 | Full design | Added task context, participant self-input with explicit priority instruction, guided reflection cue, and behaviour summary in the model prompt. |
| A1 | Reduced additional task context | Other design elements remain; the participant's self-input is still available. |
| A2 | Removes the explicit instruction to prioritize the participant's own explanation | The participant's self-input remains in the model prompt as ordinary context. |
| A3 | Removes the guided reflection prompt | The same 15-second interval and writing opportunity remain, with a neutral waiting instruction instead. |
| A4 | Removes the behaviour summary from the model prompt | Actions continue to be logged by the application; only the summary supplied to the model is omitted. |

All conditions are intended to use the same rating scale and labels, three-candidate presentation, interaction UI, 15-second interval, post-trial experience questions, selected local model/settings, and five-task bank. The A3 contrast therefore concerns the presence of a guided cue, not a difference in available time. It should not be presented as a broad test of the psychological construct of reflection. A2 does not remove self-input, and A4 does not turn off action logging. These distinctions are important for interpreting the contrasts (Ramstad, 2026h).

### 3.2 Participants, tasks, and assignment

The planned design is within-participant. Each participant completes five short fictional microtasks and encounters each of the five conditions once. The application assigns a five-condition sequence from a ten-sequence Williams-style set and rotates the item-to-condition mapping across participants. The current implementation uses least-used allocation with a stable tie-break. This is intended to balance exposure, but the research plan explicitly describes it as counterbalanced rather than fully randomized or cryptographically secure.

The five tasks cover a booking choice (Q1), a library availability/reservation decision (Q2), a registration next-step decision (Q3), a basket interaction (Q4), and a pickup request form (Q5). Each task has its own observable action and goal criteria. The tasks are not equivalent in domain, number of controls, decision type, likely time, or cognitive demand. Counterbalancing can reduce systematic item-position imbalance, but it does not make tasks psychometrically equivalent. Objective task-goal criteria are intended for task-path quality assurance and descriptive completeness, not as a common validated performance scale (Ramstad, 2026i).

The supervisor is asked to decide whether this level of task heterogeneity is acceptable for the study's intended claims. If accepted, the analysis and discussion should acknowledge the limitation, and realized condition-by-task and condition-by-position distributions should be inspected.

### 3.3 Outcomes

The current primary outcome is a trial-level binary indicator of rationale participation:

- **Participation = 1** if submitted final text is non-empty **or** the participant explicitly selects at least one AI suggestion.
- **Participation = 0** if both final text and selected suggestions are empty.

The outcome should be derived from the raw final-text and selection fields rather than relying only on a stored flag. Four mutually exclusive contribution patterns should also be reported: final text only, selected suggestions only, both, and neither. The application's `self_text_only` category does not prove unaided authorship because the final text may have been edited after suggestions were shown. Pre-display self-input and time-to-first-character should therefore be reported separately.

Secondary behavioural measures include pre-display and final text presence/length, selected and unselected suggestion counts, task actions, task duration, waiting time, generation latency, and total trial time. The proposed post-trial experience items measure agency/control, authenticity, helpfulness, perceived influence, and mental effort. These are project-specific candidate questions, not validated scales unless established instruments are selected and cited. End-of-session open-ended feedback is also planned (Ramstad, 2026h).

## 4. Implementation and testing status

### 4.1 Work documented as implemented

The repository documents the following implementation work:

- A five-condition study flow and server-assigned five-trial schedule.
- Researcher-controlled registration of pseudonymous participant codes and schedule preparation.
- Participant-facing masking of future task identifiers and condition codes.
- Event logging for task actions, condition-specific inputs, pre-display text, model input, generated suggestions, selections, final text, timing, and technical interruptions.
- A researcher dashboard with descriptive summaries of primary participation, the four contribution patterns, rating distributions, and experience ratings.
- Authenticated CSV event export and JSON backup export.
- A mock generation provider for automated testing and a local Ollama provider for synthetic benchmark work.
- Prompt and schema checks intended to keep condition manipulations explicit and prevent the model from treating page features or logged clicks as proof of participant experience.

The readiness tracker records GitHub Actions run #400 on an earlier implementation commit as 93 tests passed with one warning, with the JavaScript syntax checks also passing. It separately records later full test-suite passes reported by the researcher after export-authentication and schedule-response changes. The latter are researcher-reported in the tracker, rather than accompanied there by a commit-specific CI run. These test records are useful engineering evidence, but do not replace manual browser validation on the exact frozen commit (Ramstad, 2026b).

### 4.2 Manual application checks still required

The repository checklist still marks the following checks as incomplete:

1. Run a complete five-trial session in a clean browser using synthetic codes.
2. Verify condition and task rotation, sequence assignment, no condition leakage, and the same 15-second interval across all conditions.
3. Verify that task advancement is logged separately from objective task-goal achievement.
4. Check that model-input, pre-display text, final text, selection/deselection, event and timing fields reconcile across the UI, event log, CSV export, and JSON backup.
5. Test refresh/resume, duplicate submissions, incomplete sessions, missing/invalid inputs, model timeouts, malformed JSON, unavailable models, and retry/failure states.
6. Manually verify the researcher dashboard and participant flow in the intended local browser environment.

The application has a documented security limitation: pseudonymous participant codes are identifiers, not authentication credentials for participant/session endpoints. Researcher export authentication has been added, but that does not make the participant endpoints production-secure. The repository therefore instructs the researcher to keep the server bound to localhost and not expose the prototype to a network until the remaining security review is complete (Ramstad, 2026b; Ramstad, 2026j).

## 5. Synthetic local-model benchmark

### 5.1 Protocol and execution

The benchmark compared the exact local Ollama tags `llama3.2:3b` and `llama3.1:8b` using the same ten fictional cases across all five conditions. Three independent full repeats were saved on 2 November 2026. Each repeat made 100 requests: two models multiplied by five conditions multiplied by ten cases. This yields **300 requests in total, 150 per model**. The benchmark used prompt version `evidence-grounding-v2`, temperature 0.2, JSON output, non-streaming requests, and a 120-second timeout. All nine static prompt-manipulation checks were true in all three repeats (Ramstad, 2026e, 2026f, 2026g).

These are synthetic engineering tests. The cases are deliberately varied examples, not a representative sample, validated stimuli, a human pilot, or evidence of treatment effects. The results must not be reported as participant findings.

### 5.2 Reliability and latency

| Metric across the three repeats | `llama3.2:3b` | `llama3.1:8b` |
|---|---:|---:|
| Requests | 150 | 150 |
| Valid JSON | 100% | 100% |
| Exactly three non-empty candidates | 100% | 100% |
| Recorded request failures | 0 | 0 |
| Run-level median latency range | 1.60-1.68 s | 4.59-4.69 s |
| Warm-request median range | 1.60-1.67 s | 4.55-4.68 s |
| Warm-request p95 range | 2.04-2.08 s | 5.09-5.45 s |
| Cold-start latency range | 6.85-7.24 s | 9.96-10.72 s |

The smaller model was approximately 2.8 times faster on the run-level median comparison. Both models met the provisional warm p95 target of less than eight seconds in these runs. Latency remains hardware- and runtime-dependent. The saved summary files contain model tags, prompt version, generation settings, and timings, but do not fully record all runtime provenance required for a frozen study configuration, such as the exact Ollama version, model digest/quantization, and a prompt hash.

### 5.3 Candidate quality diagnostics

The automatic checks covered 900 generated candidates from the three repeats:

- All 900 candidates were within the configured 8-25 word range.
- 835 of 900 candidates (92.8%) contained first-person language; 65 candidates (7.2%) did not.
- `llama3.2:3b` had 429/450 first-person candidates (95.3%) overall. Its A2 rate was lower at 82/90 (91.1%).
- `llama3.1:8b` had 406/450 first-person candidates (90.2%) overall. Its condition-level rates were lower in A1 (91.1%), A2 (86.7%), and A4 (84.4%).
- There were 37 case-specific watch-pattern hits, all associated with the Q4 basket-state pattern. The rule is a review prompt, not a fact checker, and can flag cautious wording about uncertainty as well as unsupported assertions.
- Across 900 unique pairwise candidate comparisons, 95 (10.6%) had token Jaccard similarity of at least 0.5. The mean was 0.277 and the median was 0.25. These are surface-level overlap measures, not validated semantic-diversity scores.

Two examples illustrate why manual review is still required. In a Q1 case where the participant input described difficulty finding cancellation terms, a candidate extended this to difficulty cancelling the booking itself. In a sparse Q1 case with only a price-details click recorded, a candidate described the price details as clearly presented. These examples illustrate possible over-inference from limited evidence; they are not evidence about human participants (Ramstad, 2026d).

### 5.4 Manual review and provisional model position

Each repeat produced a blinded review sheet with 100 trial rows. Across all three sheets, **zero rows have been scored** in the review fields for grounding, rating consistency, self-input continuity, candidate diversity, neutrality, condition fidelity, unsupported claims, or reviewer notes (Ramstad, 2026d). The model-selection protocol recommends two reviewers where feasible, or at least a second independent reviewer on a stratified subset covering both models, all conditions, and the case profiles. It also recommends adjudicating disagreements and setting acceptance thresholds before revealing model identities (Ramstad, 2026c).

A provisional engineering preference is to prioritize `llama3.2:3b` for manual review because it is substantially faster and has higher overall first-person compliance. This is **not a model selection**. Its A2 first-person rate is below the protocol's provisional 95% target, and automatic metrics cannot establish grounding, neutrality, semantic diversity, or condition fidelity. No exact model tag/settings should be frozen until the blinded review is complete and the supervisor has approved the selection criteria.

## 6. Research-design and analysis decisions for supervisor review

The repository contains candidate analytical methods, but the confirmatory analysis is not frozen. The current plan proposes four contrasts: A0 versus A1, A2, A3, and A4. It considers a participant-clustered marginal logistic GEE adjusted for condition, task, and trial position, with paired exact McNemar comparisons and participant-bootstrap risk-difference intervals as a simpler sensitivity analysis. Holm adjustment is proposed for the four primary contrasts. These methods are candidates, not a supervisor-approved analysis plan (Ramstad, 2026h).

The supervisor is asked to confirm or amend the following before human outcomes are examined:

- The precise estimand and interpretation of the binary participation outcome.
- Which analysis is primary and which is sensitivity analysis.
- The complete-session rule and treatment of incomplete sessions, withdrawals, technical failures, duplicate codes, missing ratings, and protocol deviations.
- The target sample size and power/sensitivity assumptions, including the smallest effect of practical interest and the purpose of power across four planned contrasts.
- Whether Holm adjustment is appropriate for the four planned primary contrasts and how secondary outcomes will be handled.
- Whether the five project-specific experience questions are retained, revised, or replaced with established instruments.
- Whether rationale-content scoring is retained as exploratory. If retained, a scoring rubric and reviewer procedure should be frozen before scoring; a single-rater design cannot establish inter-rater reliability.

The power simulation in the repository uses illustrative defaults. It is a sensitivity tool, not a justified sample-size recommendation. Assumptions about baseline participation, meaningful effects, and within-participant dependence require justification or should be reported as a range (Ramstad, 2026h).

## 7. Ethics, privacy, and participant materials

The participant information and consent material currently in the repository is explicitly marked as a draft and not approved for recruitment. It is an outline and checklist, not a completed participant information sheet or institutionally approved consent form. It still needs the institution/researcher details, purpose, procedure and duration, risks, data fields, access, storage, retention/deletion, voluntary participation, withdrawal process, contact details, and applicable review/approval information (Ramstad, 2026a).

The application records pseudonymous participant codes, task interactions, ratings, written responses, model inputs/outputs, and timing/event data. The repository does not establish that this data is legally anonymous. The supervisor and institution must determine whether the planned data and any associated key or indirect identifiers constitute personal data and which legal and institutional procedures apply. OsloMet's guidance for bachelor and master's projects states that the supervisor normally takes responsibility for project management and should assess with the student whether personal information is necessary and whether the project should be reported to Sikt (OsloMet, 2025).

If the project processes personal data and OsloMet is the responsible institution under an agreement with Sikt, Sikt states that the Notification Form should be submitted no later than 30 days before data collection and that the researcher must wait for Sikt's assessment before beginning collection (Sikt, n.d.-a). This condition is not a finding that Sikt definitely applies to this project; applicability must be confirmed with the supervisor and the relevant OsloMet function. NESH's guidance also makes clear that ethical consent is a separate obligation from the legal basis for processing personal data. Participants should receive understandable information and give voluntary consent, with a meaningful ability to stop or withdraw according to the approved procedure (NESH, 2024).

The repository currently contains no approval or assessment reference. This should be corrected once the supervisor and institution determine the relevant route and any required review is complete. The report does not provide legal advice or substitute for an institutional determination.

**Schedule implication:** the research plan records 20 November 2026 as the stated course deadline. As this report is dated 2 November 2026, that is 18 days away. If Sikt notification is required and has not already been submitted, the published 30-day advance-submission requirement means the project should not assume that human data collection can begin by the course deadline. The supervisor should advise on a feasible and compliant scope or timeline adjustment rather than compressing or bypassing review.

## 8. Recommended sequence before any participant-facing activity

1. **Supervisor design review.** Confirm the research question, condition definitions, task heterogeneity, exact questionnaire wording, primary outcome, estimand, analysis, sample-size rationale, missing-data rules, and whether exploratory content scoring is retained.
2. **Institutional ethics and privacy review.** Determine the applicable OsloMet process, Sikt applicability, lawful basis, participant information, consent, withdrawal, storage, access, retention/deletion, and any required assessment or approval. Record the decision and reference.
3. **Finish model review.** Complete the blinded scoring sheets, adjudicate watch-pattern hits and unsupported claims, review each condition separately, confirm runtime provenance, and select/freeze the exact model and settings using pre-agreed criteria.
4. **Manual application and security validation.** Run the full five-trial flow on the exact release candidate using synthetic codes, reconcile events and exports, test recovery/failure cases, and resolve the participant-endpoint security limitation. Keep the app local until this review is complete.
5. **Freeze the protocol.** Record the code commit, task bank, questionnaire, condition matrix, assignment method, prompt version/hash, model version/settings, analysis plan, sample-size rationale, exclusions/missingness rules, consent materials, and data-management plan.
6. **Document a go/no-go decision.** Only after the applicable requirements are met should the supervisor authorize a feasibility pilot. Assess task clarity, burden, timing, cue comprehension, model reliability, logging, and data quality. Decide in advance whether pilot data are excluded or may be included, and whether changes require renewed review.
7. **Main study.** Begin recruitment and main collection only under the approved protocol and after a separate documented go decision. Do not commit human data or identifiable/sensitive participant information to Git.

## 9. Supervisor decision checklist

Please mark each item as **approve**, **revise**, or **not applicable**, and record the decision or required change in the notes column.

| Review item | Supervisor decision / notes |
|---|---|
| Research question and contribution are sufficiently focused. |  |
| A0-A4 manipulations isolate the intended components and are described accurately. |  |
| Five non-equivalent tasks are acceptable, with appropriate limitations and task/position checks. |  |
| Assignment/counterbalancing scheme is acceptable. |  |
| Exact task instructions, questionnaire wording, rating labels, and N/A handling are finalized. |  |
| Primary outcome, estimand, and four contribution patterns are approved. |  |
| Primary/sensitivity analyses, multiplicity correction, complete-session rule, and exclusions are approved. |  |
| Sample-size and power/sensitivity assumptions are justified. |  |
| Secondary experience items and any content-quality evaluation are approved or removed. |  |
| Manual model review procedure and acceptance thresholds are approved. |  |
| Exact model tag, runtime, prompt version, and generation settings are selected and frozen. |  |
| Participant information, consent, withdrawal, and debriefing materials are approved. |  |
| Sikt/institutional ethics and privacy route is determined, and any required assessment/approval is documented. |  |
| Data storage, access, retention/deletion, backup, code-key handling, and model data flow are approved. |  |
| Browser end-to-end checks, exports, recovery tests, and security review pass on the frozen commit. |  |
| Feasibility pilot is authorized and the treatment of pilot data is pre-specified. |  |
| Final go/no-go for recruitment and main data collection is documented. |  |

### Questions where a direct supervisor decision is especially important

1. Is the proposed within-participant five-condition design and the five-task bank acceptable despite task non-equivalence?
2. Should the primary inferential analysis be the proposed GEE, with paired McNemar as sensitivity, or should another approach be pre-specified?
3. What sample size and smallest effect should the study be designed to assess, given the four planned contrasts and the remaining time?
4. Should the five current experience questions be retained as exploratory project-specific items, or replaced with validated instruments?
5. Which OsloMet ethics and privacy procedures apply, and does this project require a Sikt notification or another assessment before recruitment?
6. Is a feasibility pilot still appropriate within the course timeline, or should the scope be adjusted to a fully synthetic/software evaluation if approval and validation cannot be completed in time?

## 10. Overall readiness decision

| Area | Current evidence | Status |
|---|---|---|
| Research concept and condition definitions | Documented in design version 0.6; supervisor decisions remain open. | Needs supervisor review |
| Synthetic software tests | Earlier CI evidence and later researcher-reported local passes are documented; exact-commit browser QA remains open. | Partially complete |
| Local model benchmark | Three full repeats, 300 requests, reliable JSON/schema output, and latency recorded. | Completed as synthetic engineering benchmark |
| Candidate quality and model selection | Manual review sheets remain unscored; model not selected/frozen. | Not complete |
| Analysis and sample size | Candidate methods and power-sensitivity tooling exist; no final approved plan. | Not complete |
| Participant materials and consent | Draft outline only. | Not approved |
| Ethics, privacy, and data management | Applicability and approval references not recorded. | Not confirmed |
| Application security and manual end-to-end validation | Participant codes are not authentication; manual flow and security checks remain open. | Not complete |
| Feasibility pilot and main collection | No documented authorization. | Not authorized |

**Final recommendation: do not recruit or collect human-participant data yet.** The appropriate next milestone is a supervisor design and protocol review, followed by institutional privacy/ethics determination, manual model-quality review, and technical/security validation. If any required gate cannot be completed in time, the study scope or schedule should be revised with the supervisor. Synthetic results must remain clearly separated from human-participant findings.

## References

National Committee for Research Ethics in the Social Sciences and the Humanities. (2024). *Guidelines for research ethics in the social sciences and the humanities* (5th ed.). https://www.forskningsetikk.no/en/guidelines/social-sciences-and-humanities/guidelines-for-research-ethics-in-the-social-sciences-and-humanities/

OsloMet. (2025, July 8). *Data privacy in bachelor’s and master’s theses*. https://student.oslomet.no/en/behandling-av-personopplysninger-i-studieoppgaver

Ramstad, P. K. (2026a). *Human-study materials (draft; not approved for recruitment)* [Project document]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/study/human_study_materials.md

Ramstad, P. K. (2026b). *Implementation and human-study readiness tracker* [Project document]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/study/implementation_readiness_tracker.md

Ramstad, P. K. (2026c). *Local Llama benchmark protocol (synthetic only)* [Project protocol]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/study/model_benchmark_protocol.md

Ramstad, P. K. (2026d). *Model benchmark quality checks and blinded qualitative-review files (repeats 1-3)* [Synthetic benchmark outputs]. GitHub. https://github.com/PetterRamstad/ACIT4080/tree/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/analysis

Ramstad, P. K. (2026e). *Model benchmark repeat 1 summary* [Synthetic benchmark data]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/analysis/model_benchmark_repeat_1_summary.json

Ramstad, P. K. (2026f). *Model benchmark repeat 2 summary* [Synthetic benchmark data]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/analysis/model_benchmark_repeat_2_summary.json

Ramstad, P. K. (2026g). *Model benchmark repeat 3 summary* [Synthetic benchmark data]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/analysis/model_benchmark_repeat_3_summary.json

Ramstad, P. K. (2026h). *Research plan (design version 0.6)* [Project document]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/study/research_plan.md

Ramstad, P. K. (2026i). *Task bank review: revised goals, actions and comparability risks* [Project document]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/study/task_bank_review.md

Ramstad, P. K. (2026j). *Technical and feasibility pilot checklist* [Project checklist]. GitHub. https://github.com/PetterRamstad/ACIT4080/blob/feature/researcher-dashboard-completion/projects/rationalizer-ablation-study/study/pilot_checklist.md

Shih, M. T., Wu, P. Y., Chang, Y. C., Yen, G. Y.-C., & Chan, L. (2026). Rationalizer: Leveraging LLM to support user providing the rationales behind the rating of Likert scale questionnaires. In *Proceedings of the 31st International Conference on Intelligent User Interfaces* (pp. 85-105). Association for Computing Machinery. https://doi.org/10.1145/3742413.3789171

Sikt. (n.d.-a). *Notification form for personal data*. Retrieved November 2, 2026, from https://www.sikt.no/en/studere-eller-forske/notification-form-personal-data

Sikt. (n.d.-b). *Vurdering av innsendte meldeskjema*. Retrieved November 2, 2026, from https://www.sikt.no/nb/studere-eller-forske/meldeskjema/vurdering-av-innsendte

---

**AI-use and verification note:** This working report was assembled with AI assistance from the project repository, the saved synthetic benchmark outputs, the uploaded Rationalizer paper, and official OsloMet/Sikt/NESH guidance. The researcher should verify each factual statement, confirm institutional details with the supervisor, and disclose AI assistance in accordance with the course's requirements before reusing the text in assessed academic work.