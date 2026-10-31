# Technical and feasibility pilot checklist

## Synthetic software tests
- [ ] Python tests pass on the exact branch/commit.
- [ ] Browser JavaScript syntax check passes.
- [ ] Researcher CSV export returns 401 without admin login and succeeds only with configured admin credentials.
- [ ] Session starts/resumes with a pseudonymous code and server schedule.
- [ ] Five assigned trials have each condition once and each item once.
- [ ] Condition assignment and item mapping are not exposed in the participant-facing page or unnecessary public API payloads; inspect network responses, not only rendered text.
- [ ] Server rejects events and responses for the wrong condition, item, or trial position.
- [ ] Trial response advances exactly one position; duplicate response is rejected.
- [ ] Session feedback is rejected until all five trials are complete.
- [ ] Condition order and item mapping satisfy the scheduling balance tests.
- [ ] All conditions use the same 15-second interval.
- [ ] A0/A1/A2/A4 show guided cue; A3 shows neutral cue; the writing field/time are otherwise equal.
- [ ] Each task has an explicit path through its available choices and a documented objective goal rubric.
- [ ] The task-completion event records participant advancement separately from observed goal achievement.
- [ ] Event summaries include relevant state values (selected option, decisions, basket count/total, pickup and submission result) without inferred attitudes.
- [ ] Booking criteria distinguish a low-price but non-refundable option from qualifying cancellation choices.
- [ ] Library and registration alternatives record either decision without marking one preference as inherently correct.
- [ ] Basket state and total recalculate correctly after additions and optional removals; the task does not ask participants to rate feedback clarity before the related Likert item.
- [ ] Form validation can be recovered by selecting a location and submitting successfully.
- [ ] Task-state restoration displays logged actions correctly in read-only review mode.
- [ ] Task actions are logged and the generated behavior summary is derived from those actions.
- [ ] A4 omits behavior notes from the prompt but task events remain logged.
- [ ] Public `/api/conditions` response does not reveal full manipulation metadata for every condition.
- [ ] Initial/model-input/pre-display/final text snapshots are distinct fields.
- [ ] Empty initial text and empty final text are accepted.
- [ ] Candidate selection/deselection and outcome rating values preserve skipped vs. NA.
- [ ] Generation timeout, malformed JSON, Ollama unavailable, uninstalled model and retry are recorded/handled.
- [ ] Export includes condition, item, participant code, trial position and user outcomes.
- [ ] Test only with synthetic codes and mock outputs.

## Ollama validation after model selection
- [ ] Ollama runs locally at the configured base URL.
- [ ] Exact model name from `ollama list` is configured; no placeholder remains.
- [ ] The model returns valid JSON with exactly three non-empty rationale strings.
- [ ] Context, self-input priority, and behavior-summary manipulations pass prompt tests.
- [ ] Output format, inference duration and failure rate are recorded across synthetic cases.
- [ ] Model tag/revision, Ollama version and generation settings are frozen.
- [ ] Model and privacy/data-flow approach are reviewed before human pilot.

## Study design before an authorized pilot
- [ ] Supervisor reviews the revised five microtasks, their unequal success criteria, five-trial burden, participation definition and guided-reflection manipulation.
- [ ] Primary outcome and missing-session rule are confirmed.
- [ ] Item/condition rotation and first-order carryover balancing are reviewed.
- [ ] Sample-size/power assumptions and multiple-contrast correction are documented.
- [ ] User-report questions and single-rater content rubric are frozen or content rating is dropped.
- [ ] Participant information, consent, data flow, withdrawal, retention/deletion and security are approved.
- [ ] Required ethics and personal-data procedures are complete before recruitment.

## Feasibility pilot (only after authorization)
Check task clarity, timing, whether mini-tasks create meaningful action records, burden of five trials plus repeated ratings, condition cue comprehensibility, Ollama latency/failure, logging/export, and whether participants understand suggestions are optional. Also check that task goals do not imply a desired rating and that continuing is not confused with objective success. Pilot data do not automatically become main-study evidence; document changes and whether review must be updated.
