# Data dictionary: five-trial user-effects study

Collect only fields allowed by the approved protocol. Use pseudonymous codes and do not store direct identifiers in the research database.

## Session and assignment
- `participant_code`: pseudonymous session code; the researcher should allocate a unique code.
- `sequence_index`: Williams-style condition order index.
- `item_rotation`: item-to-condition mapping rotation.
- `schedule_json`: five assigned trials with zero-based position, condition code and task ID.
- `next_index`: next response position; increments after an accepted response.
- `trial_position`: zero-based position 0-4 for the response. The server validates it against the assigned schedule.
- `condition_code`: A0-A4; not shown to the participant in the interface.
- `item_id`: Q1-Q5; the five short interactive tasks rotate across conditions across participants.

## Event log
- `event_id`: local sequential key.
- `timestamp_utc`: server-side event time.
- `event_type`: event kind such as `task_action`, `task_completed`, `rating_submitted`, `reflection_interval_started`, `reflection_interval_completed`, `model_input_snapshot`, `generation`, `suggestions_displayed`, `candidate_selected`, `candidate_deselected`, `response`, or `session_feedback`.
- `payload_json`: event-specific fields. Some values contain user text, so access and retention must be controlled.
- `task_actions`: ordered interaction events captured during the small prototype task, including relevant event-specific state such as selected options, decision values, basket totals, field selections and validation/submission outcomes.
- `participant_advanced`: true when the participant presses the transition button; this is not itself evidence of task-goal achievement.
- `goal_criteria`: human-readable description of the task-specific rule used for the implementation-level completion check.
- `goal_achieved`: Boolean derived from the prototype task’s deterministic state and logged actions; it is not a validated usability or competence score.
- `goal_status`: `observed_achieved` or `not_observed` according to the task-specific rule. Do not interpret `not_observed` as proof the participant failed or lacked understanding.
- `result_state`: structured, task-specific end state, e.g. selected trip/policy, library decision, registration decision, basket count and total, or form validation/submission status.
- `behavior_notes_text_to_model`: summary of observed actions passed to the model in A0-A3; omitted from A4. A4 still logs the task actions for behavioral analysis.
- `prompt_template_version` and `prompt_sha256`: allow a condition-fidelity audit without storing a second copy of the rendered prompt.

## User outcomes
- `rating`: 1-7 response to the task item.
- `self_input_to_model`: exact initial text sent to the model after the interval ends.
- `pre_display_text`: text present immediately before suggestions are displayed.
- `final_text`: editable final rationale.
- `selected_rationales`: candidates explicitly selected.
- `not_selected_rationales`: candidates not selected. Do not interpret as explicit rejection.
- `rationale_participation`: selected primary outcome, 1 if final text is non-empty OR one or more suggestions were selected; otherwise 0. Analysis derives this from raw fields and audits disagreement with the stored flag.
- `participation_category`: one of `self_text_only`, `suggestions_only`, `both`, or `none`. These are final-text/selection patterns, not proof of unaided authorship.
- `self_input_before_suggestions_present`: whether pre-display text was non-empty.
- `time_to_first_character_ms`: time from rating selection to first text entry; null if no text was entered.
- `reflection_wait_ms`: actual 15-second interval duration.
- `generation_ms`: model inference duration after the interval.
- `task_duration_ms`: time spent in the interactive task.
- `elapsed_ms`: time from rating selection to saving the trial.
- `outcome_ratings.agency/authenticity/helpfulness/influence/effort`: participant's 1-7 responses; `NA` means explicitly not applicable; `null` means skipped.

## Data minimization
Do not store raw keystrokes by default. The snapshots, first-character timestamp, candidate selections, and task-action logs are intended to answer the user-effects questions without full keystroke recording. Confirm data minimization, access, retention/deletion, withdrawal handling, export security and backup practices before collection.


## Analysis-derived audit fields

The analysis derives rationale_participation_derived, final_text_present_derived, selected_suggestion_count_derived, suggestions_selected_derived, participation_pattern_derived and self_text_present_derived. The stored convenience flag is compared with the derived primary outcome to create stored_primary_outcome_mismatch. The derived outcome is used for analysis; the stored flag is a data-integrity check rather than the sole source of truth.
