# Data dictionary

Collect only fields approved in the final protocol. Use pseudonymous participant codes and do not collect names or direct identifiers in the study database.

| Field | Meaning | Notes |
|---|---|---|
| event_id | Local sequential event record | Database key |
| timestamp_utc | UTC timestamp | Server event time |
| participant_code | Pseudonymous code | Keep any code key separately and securely |
| condition_code | A0-A4 | Must eventually be locked by a session scheduler |
| item_id | Scenario/question identifier | Record item-bank version |
| event_type | Event name | Examples: initial_response_submitted, generation, candidate_selected, response |
| payload_json | Event-specific values | May contain text; restrict access |
| generation_ms | Local model request duration | Not a quality measure |
| generator.model | Configured model label | Also record exact revision and runtime |
| initial_text | Explanation before suggestions | Needed for pre/post comparisons |
| final_text | Participant's final explanation | Analyze separately from generated candidates |
| selected_rationales | Suggestions selected | Candidate-level events preferred |
| ignored_rationales | Suggestions not selected | Non-selection is not necessarily explicit rejection |
| elapsed_ms | Time to save | Browser-based and approximate |
| reflection_ms | Initial submission until later workflow | Validate inclusion of network latency |

## Planned exports

- Event-level CSV: one row per event, including JSON payload.
- Derived item-level table: one row per participant x item x condition.
- Rater table: anonymized text IDs, rubric scores, rater IDs, and adjudication flag.
- Study metadata: protocol version, item-bank version, app commit, model/runtime revision, prompt version, exclusions, and deviations.

Before collection, define retention/deletion, access controls, withdrawal handling, backup practices, and fields essential to preregistered outcomes.
