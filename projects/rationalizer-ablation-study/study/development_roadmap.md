# Development roadmap and project status

**Deadline: 20 November 2026.** Prioritize feasibility and validity before optional scope. This remains a preparation prototype; no participants have been recruited through this work and the human study has not been completed.

## Selected choices

- Primary outcome: final text non-empty OR at least one explicitly selected AI suggestion; retain text-only, suggestions-only, both and neither patterns, plus pre-display self-input.
- Model: benchmark Llama 3.2 3B and Llama 3.1 8B locally through Ollama on identical synthetic prompts. The benchmark does not automatically select a winner.
- Task bank: clarify goals for the five fictional tasks and document non-equivalence risks.
- Analysis: compare participant-clustered logistic GEE adjusted for condition, item and trial position with paired exact McNemar comparisons and bootstrap risk-difference intervals. Holm-adjust the four A0-versus-ablation contrasts.
- Power: sensitivity simulation over baseline participation, meaningful effect and dependence assumptions. Defaults are illustrative only.
- UX: retain agency, authenticity, helpfulness, influence and mental effort as separate project-specific ratings.
- Qualitative: hybrid deductive/inductive codebook, preserving negative and contradictory cases.
- Rationale quality: blind, shuffled self-rating of every usable non-empty final rationale; one rater and exploratory status.
- Report help: checklist, evidence matrix, result table templates, APA metadata checks and critique of the student’s own draft, not copy-ready report prose.

## Workstream A: implementation and validation

- [x] FastAPI/browser prototype, Ollama adapter, local event log and CSV export.
- [x] Five-condition assignment, Williams-style orders and rotated item mapping.
- [x] Matched 15-second interval; A3 has neutral wait instead of guided cue.
- [x] Log self-input, pre-display/final text, selections, UX ratings, task actions and timing.
- [x] Derive combined participation and all four response patterns in analysis.
- [x] Candidate GEE and paired McNemar comparison with Holm correction.
- [x] Scenario-based power simulator.
- [x] Synthetic-only Ollama benchmark and static prompt-manipulation checks.
- [x] Update main research plan and condition matrix with selected design decisions.
- [x] Redesign the five fictional task paths with explicit choices, state-grounded action summaries, and separate observed goal-criteria fields; document remaining non-equivalence.
- [x] Add hybrid qualitative codebook and blind self-rating procedure; researcher review remains.
- [x] Populate a 13-source focused literature evidence matrix and extend APA references.
- [ ] Verify 12-15 literature candidates in full text; the matrix is a screening starter, not a finished review.
- [x] Add synthetic API test for a five-response session, CSV export and CSV-to-analysis ingestion.
- [ ] Manually run a complete browser-based five-trial session on localhost; exercise every new task path, validate goal-status payloads, and check refresh/resume and read-only task-state restoration.
- [ ] Run benchmark on the actual RTX 4070/12 GB VRAM/32 GB RAM machine, inspect outputs and select/freeze exact model tag/settings.
- [ ] Justify power assumptions and freeze primary estimand, incomplete-session rule and multiplicity plan.
- [ ] Review GEE convergence/sparse outcomes and compare with paired sensitivity analysis on synthetic fixtures.
- [ ] Freeze code, prompts, task bank, model settings and analysis before any human data collection.

## Researcher-owned items

Recruitment and formal-requirement handling remain with the researcher and are intentionally not duplicated as AI tasks. Supervisor support to proceed does not prove that every applicable requirement has been completed. The researcher retains responsibility for confirming the actual protocol and safeguards before any collection.

Methodological assumptions still needing justification: baseline participation, smallest effect of practical interest, dependence range, incomplete-session handling, and whether optional single-rater content scoring is worth the time. Exact Llama model choice remains with the researcher after benchmarking.

## Deadline checkpoints

**13-17 October:** run CI, review revised task paths and prompt manipulation, inspect synthetic analysis fixtures and confirm the local benchmark can run.

**18-24 October:** complete a synthetic five-trial session, inspect exports/resume behavior, compare power scenarios and analysis alternatives. Freeze design decisions before any permitted pilot.

**25-31 October:** feasibility pilot only if the researcher confirms required safeguards/approvals are in place. Label it feasibility evidence; if model, prompt or protocol changes follow, do not claim it is independent confirmatory evidence.

**1-7 November:** go/no-go for model, tasks, data schema and analysis freeze. If valid collection cannot fit, seek a supervisor/instructor-approved scope adjustment.

**8-14 November:** conduct sessions only if the researcher confirms all applicable requirements are satisfied; otherwise follow only an approved fallback. Synthetic data remain software tests.

**15-18 November:** validate export, run the frozen analysis, show uncertainty/limitations, and write the report independently.

**19-20 November:** final audit of assessment requirements, word count, APA metadata, AI-use log and appendices.

## Stop/go rule

Do not imply a valid or adequately powered human study was completed if collection is incomplete or infeasible. Do not bypass requirements or present synthetic outputs as participant results.