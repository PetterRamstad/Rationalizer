# Data dictionary: user-effects ablation study

Collect only fields approved in the final protocol. Use pseudonymous participant codes and do not collect direct identifiers in the study database.

| Field/event | Meaning | Analysis notes |
|---|---|---|
| event_id | Sequential event record | Local database key |
| timestamp_utc | Server event timestamp | Use with client-relative time |
| participant_code | Pseudonymous study code | Keep any linkage key separately and securely |
| condition_code | A0-A4 | Must eventually be assigned and locked by a session scheduler |
| item_id | Scenario/task identifier | Record item-bank and mapping versions |
| task_action | Participant action during the prototype microtask | E.g. open policy, inspect availability, click add-to-basket, select a pickup location |
| task_completed | Participant says they are done with the microtask | Includes ordered task events and a derived summary |
| rating_submitted | The participant's Likert rating | Trial time origin |
| first_character_entered | First time text input begins after rating | Supports time-to-first-character |
| reflection_wait_completed | Assigned pre-generation wait elapsed | Distinguish enforced wait from model latency |
| model_input_snapshot | Self-input snapshot sent to generation | May differ from text immediately before suggestions appear |
| generation | Candidate output and generation metadata | Generated-text quality is secondary, not the primary outcome |
| suggestions_displayed | Candidate set became visible | Includes pre-display text snapshot and relative time |
| candidate_selected / candidate_deselected | Participant selects/deselects a suggestion | Observed behavior; non-selection does not prove rejection |
| response | Saved item response | Stores final text, outcome ratings, timings and derived participation fields |
| item_completed | Completion event | Contains summary counts/timing |
| session_feedback | Reserved for future session-level open-ended answers | Full multi-item session workflow is not yet implemented |

## Response fields

| Field | Meaning |
|---|---|
| self_input_to_model | Exact self-input snapshot included in the generation request |
| pre_display_text | Text present immediately before suggestions were displayed |
| final_text | Final editable explanation |
| selected_rationales | Candidate texts selected by the user |
| not_selected_rationales | Candidates not selected; these are not necessarily explicitly rejected |
| outcome_ratings.agency | Perceived control over the final explanation |
| outcome_ratings.authenticity | Whether the final explanation reflects the user's view |
| outcome_ratings.helpfulness | Whether suggestions helped express the user's reasoning |
| outcome_ratings.influence | Self-reported influence on the explanation |
| outcome_ratings.effort | Perceived mental effort |
| time_to_first_character_ms | Elapsed time from rating to first typed character; null if none |
| reflection_wait_ms | Actual enforced wait before generation request |
| generation_ms | Inference request latency |
| elapsed_ms | Total time from rating submission to save |

For outcome_ratings, null means the question was skipped, NA means explicitly not applicable, and integer 1-7 means a selected response. Preserve that distinction during analysis.

## Derived primary candidate

rationale_participation is currently defined as a non-empty final explanation OR at least one selected suggestion. Confirm this definition before preregistration and keep it fixed during confirmatory analysis. Keep separate variables for any initial text, text present just before suggestions, and final text; they answer different user-behavior questions.

## Data minimization and reproducibility

Do not store raw keystrokes by default. Keep initial/model-input/pre-display/final snapshots and task action events only if approved and necessary for planned analyses. The generation log records prompt-template version and prompt hash rather than a duplicate rendered prompt, while separately logging the inputs needed to audit condition manipulation. Define access, retention/deletion, withdrawal handling, backup, and data export controls before collection.
