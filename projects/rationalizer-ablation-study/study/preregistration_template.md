# Preregistration: five-condition user-effects ablation (design v0.6)

> **Registration status (read first).** According to the researcher, a registration was made before data collection began and later had to be recreated. This document is that recreation, written on 15 November 2026, after 9 sessions had been completed. The design, primary outcome, conditions, analysis candidates and multiplicity correction were fixed on 13 October 2026, before any participant data existed (see `design_decisions_and_open_issues.md`, "Decision update: 13 October 2026"). Rules added on 15 November, after results had been viewed, are marked **[post hoc, 15 Nov]**. All inferential results are to be reported as **exploratory**. The original registration was dated 1 November 2026.
>
> Choices for open items were recorded by the researcher on 15 November 2026 in the decision checklist (https://claude.ai/artifact/6oC7cHmGzMqBk9UJ2cKQuw).

## Project metadata
- Study title: Which Parts of Rationalizer Matter to Users? A Component Ablation Study of LLM-Supported Questionnaire Rationales
- Researcher/institution: Petter Kjørrefjord Ramstad, ACIT4080, OsloMet – Oslo Metropolitan University
- Supervisor sign-off: The supervisor has approved the design, including the items listed under "Design and conditions".
- Protocol/version date: Design v0.6, decisions frozen 13 October 2026; this registration written 15 November 2026.
- Repository commit: `93e6a8b` (3 Nov 2026) was the app version for P001–P007; app code merged on 15 Nov 2026 (`5579532`, `df9caca`) was live for P008, P009 and P014. Current HEAD at time of writing: `42f529f`. See "Protocol deviations".
- Ollama version: 0.40.14
- Exact model tag/revision: `llama3.2:3b` (Llama 3.2, 3.2 B parameters, Q4_K_M quantisation) for every session. Ollama checks that the model it reports matches this exact tag on every call.
- Generation settings: temperature 0.2, three candidates per request, JSON output; no fixed seed.
- Prompt-template version: logged as `user-effects-0.6` in every generation event. The logged label hides a mid-study change in the grounding instructions; see "Protocol deviations".
- Item-bank version: five fictional tasks Q1–Q5 (booking, library, registration, basket, form) as revised on 15 October 2026 (`task_bank_review.md`).
- Condition schedule version: `williams-5-v1` (ten Williams-style condition sequences × five item rotations, assigned by the server).

## Research question
How do Rationalizer's context, explicit self-input prioritization, guided reflection cue, and behavior grounding affect user participation and experience when providing questionnaire rationales?

- RQ1–RQ3 as in `research_plan.md` (participation, response patterns, user-rated experience).
- RQ4: What do participants say in session-end open-ended answers about helpfulness, influence and problems with the interaction?

## Primary outcome
Trial-level combined participation = 1 when final text is non-empty OR at least one AI suggestion is explicitly selected; otherwise 0. Recompute from the raw final-text and selection fields in analysis. Report four response patterns (final text only, suggestions only, both, neither); final text only does not prove unaided authorship.
- Confirmed definition: As above; confirmed by the supervisor. Whitespace-only final text counts as empty.
- Unit and denominator: One trial = one participant × one condition. Denominator = submitted trials in that condition among included sessions (5 trials per included participant).
- Rule for missing/incomplete trials: Only the latest submitted response for each participant × condition × item is analysed (earlier revisions are kept in the export). A trial with no submitted response is missing, not "non-participation".
- Minimum usable session rule: A session is included only if all five trials were submitted. This matches the `done = True` flag in the researcher's participant list. Incomplete sessions (currently P006: 2 events, no submitted trial) are excluded and reported in the participant flow.
- Candidate primary analysis: marginal logistic GEE with participant clustering and item/trial-position terms.
- Sensitivity analysis: paired exact McNemar contrasts for A0 vs A1–A4 on the same complete-session set, with participant-bootstrap risk-difference intervals.
- Apply Holm adjustment to the four planned condition contrasts.
- Primary model: Logistic GEE (exchangeable working correlation, participant clusters; condition, item and trial position as fixed terms). **Fallback [post hoc, 15 Nov]:** if the GEE cannot be estimated (A0 at 0 % or 100 %, separation, non-finite estimates, or |log-odds| > 10), its failure is reported and a **Firth-penalised logistic regression** with the same terms is reported in its place. Firth estimates stay finite under separation. Uncertainty comes from participant-level percentile bootstrap 95 % CIs (2,000 resamples); penalised likelihood-ratio p-values (Heinze & Schemper, 2002) are Holm-adjusted across the four contrasts. The paired exact McNemar analysis remains the sensitivity analysis. With current data the GEE is not estimable because A0 participation is 100 %, so the fallback applies.
- Primary contrast / four planned contrasts: A1 vs A0, A2 vs A0, A3 vs A0, A4 vs A0. No ablation-vs-ablation contrasts are tested.
- Meaningful effect of practical interest: A risk difference of 15 percentage points or more in participation, or an odds ratio of 1.5 or more. This is a judgement, not an estimate from prior studies.
- Planned multiplicity adjustment: Holm, family-wise α = .05 across the four planned contrasts.
- Power calculation inputs and result: Scenario simulation only (`analysis/power_simulation.py`, 1,000 repetitions: baseline 0.60, common OR 1.5, latent within-person ρ 0.1/0.3/0.5, n 20–80). Power to reject at least one contrast is 0.02–0.09 at n = 20–30 and 0.20–0.25 at n = 80. The achievable sample (≤ 13) is therefore far too small for confirmatory inference. The study is a **feasibility and exploratory** study, and no sample size is claimed to be justified.

## Design and conditions
Within participant, five tasks total, one per condition. Ten Williams-style condition orders with rotated item-condition mapping. Every condition receives a 15-second interval. A0/A1/A2/A4 have a guided reflection prompt; A3 has a matched neutral wait.

- Supervisor review: completed. The supervisor approved (1) the primary participation definition, (2) one task per condition with the five non-equivalent tasks, (3) A3 as a guided-cue-versus-neutral-wait manipulation of equal duration, (4) the tasks as an operationalisation of behavioral grounding, and (5) the statistical approach.
- A0 vs A3 estimates the effect of the guided reflection **cue** under a duration-matched design, not the effect of reflection time.

| Condition | What changes from A0 |
|---|---|
| A0 | Full design, including guided reflection |
| A1 | Reduced added task context |
| A2 | No explicit instruction to prioritise the participant's own explanation |
| A3 | Neutral 15-second wait instead of the guided reflection cue |
| A4 | Behavior summary left out of the generation prompt |

## Secondary outcomes
- Initial/pre-display text presence and length.
- Time to first character.
- Final-text presence and length.
- Contribution type: self text only / suggestions only / both / neither.
- Candidate selection/deselection, not-selected candidates and editing behavior.
- User-reported agency, authenticity, helpfulness, influence and effort.
- Task action summary, task duration, reflection interval, generation latency and total trial time.
- End-of-session free-text feedback.
- Exploratory self-rated content-quality scores: **not retained** (single rater, time cost before the deadline).

Scales, scoring and missingness:
- The five experience items are project-specific, unvalidated 1–7 agreement items ("1 = strongly disagree; 7 = strongly agree"), with a "Not applicable" option. Each item is analysed separately; they are not summed into a scale.
- **"Not applicable" handling [post hoc, 15 Nov]:** N/A is treated as a valid non-rating, not as a missing value to be imputed, and answers are not changed after the session. Descriptive means use all non-N/A answers. The Friedman test needs complete participant × condition sets, so it drops a participant from a measure if they answered N/A in any condition; the n per measure is reported. Current N/A counts out of 45 trials: agency 1, authenticity 1, helpfulness 4, influence 4, effort 3.
- Behavioral and timing measures are reported descriptively per condition (means, and medians where skewed). No inferential tests.
- Generated-candidate quality is not an outcome.

## Sample and recruitment
- Population and eligibility: Adults aged 18 or older who can read and write English and were not involved in building or running the project. Students and non-students were both eligible.
- Recruitment channel: Convenience sample from the researcher's personal network (friends and colleagues).
- Sample description (recorded by the researcher, not by the app): ages 18–60, about half women and half men; 4 participants with AI expertise, the rest without. Update after the final sessions.
- Target sample and power basis: No power-based target; see power scenarios above. The final sample is set by the stopping rule.
- Compensation: None; participation was voluntary and unpaid.
- Stopping rule **[post hoc, 15 Nov]:** The four outstanding listed codes (P010–P013) and three additional participants (codes P015, P016 and P017) were planned for 17 November 2026; in the end only P015 was recruited. Data collection ended on 18 November 2026 with 15 completed sessions (P001–P015), and no further participants are recruited. The decision to stop does not depend on the results.

## Data quality and exclusions
Defined before examining any further condition effects:
- **Incomplete session:** fewer than five submitted trials → excluded from all analyses, counted in the participant flow.
- **Duplicate codes:** each code is issued to one person by the researcher. A code reused by a different person would be excluded. No duplicates are known.
- **Interrupted / resumed sessions:** included if all five trials were submitted. Resumes are reported (P002: 2 resumes, P003: 1). Session length ranged 11–65 minutes (median 23). The two longest sessions (P002, P014) are included; they ran long because of issues during the session that required a break, and this is reported.
- **Technical or model failures:** a trial whose generation failed and was not retried successfully counts as a technical failure, not as non-participation. No failed generations are recorded in the current data (46 generations, 46 completed).
- **Invalid model outputs:** not excluded. Low-quality or generic suggestions are part of the condition as experienced.
- **Missing ratings:** see "Not applicable" handling above.
- **Data source:** only participant codes listed in the researcher's participant list are analysed. Synthetic and development records (e.g. `SYNTHETIC-001`, demo or LLM-simulated participants) are never included.

## Statistical analysis
- Design: within-participant, 5 conditions × 1 trial each; participant is the cluster.
- Primary: logistic GEE on trial-level participation with condition, item and trial position; odds ratios with 95 % CIs; Holm-adjusted p-values for the four contrasts. Fallback to paired exact McNemar as described above.
- Sensitivity: paired exact McNemar with participant-bootstrap (4,000 resamples) 95 % CIs for the risk difference.
- Secondary ratings: Friedman omnibus test per measure with Kendall's W; paired Wilcoxon signed-rank tests for each ablation vs A0, Holm-adjusted within each measure.
- Design balance: condition × task and condition × position tables with per-cell participation rates (`analysis/results_report.py`, section 2.1). Effects confounded with a single task cell are described as such.
- Additional sensitivity analysis: split by prompt version (P001–P007 vs P008, P009, P014 and later; see deviations).
- Alpha .05 two-sided. Effect estimates and intervals are reported alongside p-values. A non-significant result is not treated as evidence of no effect.
- Reporting rule: all planned analyses are reported whatever their outcome. Nothing is chosen because it gives a preferred p-value.
- Tools: `analysis/results_report.py --mode real`, run on an export of `data/ollama-smoke.sqlite3` filtered to included codes.

## Qualitative analysis
- Data: the five end-of-session free-text answers (helpfulness, influence, authenticity, issues, other).
- Approach: hybrid coding. Start deductively from `study/qualitative_codebook.csv` (helpfulness, perceived influence, agency and control, …), then add inductive codes for themes the codebook does not cover.
- Coder: single coder (the researcher). No inter-rater reliability is claimed.
- Contradictory and negative cases are kept and reported explicitly, including answers that contradict the participant's own ratings.
- Influence or trust is not inferred from selection clicks alone.
- Integration: qualitative themes are reported next to the matching quantitative measure (e.g. influence comments next to the influence ratings) to explain or qualify it. They are not used to "confirm" non-significant differences.

## Ethics, privacy and consent
- Approvals and agreements: approved within the course by the supervisor. No Sikt notification was made because no directly identifying data are stored in the study data. Participant contracts and the required administrative work were completed before the first session. The supervisor confirmed that the course route is sufficient.
- Consent: every participant gave written consent before taking part. No names or identifying traits are used in the study data.
- Withdrawal: participants can withdraw until the report is submitted by contacting the researcher with their code; their records are then deleted from the study database.
- Data minimisation: the app stores only a pseudonymous code. Tasks are fictional and participants are told not to enter personal information. The name-to-code key (`participant_codes.csv`) is kept by the researcher only and is never used in the report. All participants are anonymous in the report, and names in the key are not reliable identifiers (some participants asked to be entered under another label).
- Local model data flow: generation runs locally through Ollama on the researcher's machine. No participant text is sent to external services.
- Access: researcher only; the repository is private.
- Retention/deletion: study data and the name key are deleted once the final grade is set.

## Reproducibility and AI use
- Code commits and model/runtime: see "Project metadata".
- Prompt hash: every generation event stores the SHA-256 of the full prompt. Recomputing these hashes is how the prompt-version deviation below was found.
- Schedule/item mappings: stored per session in the `session_started` event.
- Analysis version: `analysis/results_report.py` with the design-balance section added on 15 Nov 2026.
- AI use: recorded in `study/ai_use_log.md`.

## Protocol deviations
1. **Generation prompt changed during data collection.** The evidence-grounding instructions were extended on a feature branch (commit `a692c6a`, 2 Nov). That branch was live for sessions from 15 Nov onward (merged into `main` the same day). Recomputing the stored prompt hashes for A1 trials shows that **P001–P007 received the original grounding prompt** and **P008, P009 and P014 received the extended prompt** ("evidence-grounding-v2", which adds that interface features and clicks are not proof of understanding or success). The event log labels both as `user-effects-0.6`. P010–P013 will run on the extended prompt. This is handled as the prompt-version sensitivity analysis and reported as a limitation.
2. **Planned GEE not estimable** with the current data (see Primary model fallback).
3. **Registration written after data viewing** (see status note at the top).

All participants saw the same start page (study-information text), as confirmed by the researcher.

## Local model benchmark
- Candidate tags: `llama3.2:3b` and `llama3.1:8b`, evaluated on 2 Nov 2026 with 10 synthetic cases per condition (`analysis/model_benchmark_expanded_summary.json` and the three repeat runs).
- Exact selected Ollama tag/version (researcher choice): `llama3.2:3b`, used for every participant session.
- Generation settings and prompt version/hash: temperature 0.2; prompt version as in "Protocol deviations"; per-trial prompt SHA-256 in the event log.
- Freeze date: model frozen before the first session (5 Nov 2026).
- Synthetic benchmark output path and manual inspection decision: `analysis/model_benchmark_*` files; the researcher chose the 3B model after reviewing these outputs.
- **Limitation:** the 3B model is small. A larger model (e.g. `llama3.1:8b` or bigger) might use the task context better and give less generic suggestions. Conditions that change the information given to the model (A1 context, A4 behavior summary) may therefore show smaller differences than they would with a larger model. Findings apply to this model and should not be generalised to Rationalizer with stronger LLMs.
