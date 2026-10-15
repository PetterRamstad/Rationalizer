# Task bank review: revised goals, actions and comparability risks

## Shared design principles

Tasks use fictional interfaces and no personal identifiers. Instructions state an actionable goal without suggesting a preferred Likert rating. Participants may choose to advance even when the objective criteria are not met. The legacy event type `task_completed` therefore means the participant chose to continue, not that the task goal was achieved. The payload separately records `participant_advanced`, a task-specific `goal_criteria`, `goal_achieved`, `goal_status`, and `result_state`.

The completion indicator is a transparent implementation rubric, not a validated measure of user competence or usability. It is used to audit task paths and completion, not as the primary outcome. Action counts remain descriptive unless a separate analysis rule is justified in advance.

## Revised task specifications

| Task | Participant instruction and meaningful choice | Available interaction paths | Observed goal criteria |
|---|---|---|---|
| Q1 booking | Compare Saver (NOK 980, non-refundable), Standard (NOK 1,200, cancellation until 24 hours before departure), and Flex (NOK 1,450, cancellation until 2 hours before departure). Select an option below NOK 1,500 that allows cancellation until 24 hours before departure or later. | Open cancellation terms for one or more options; select Saver, Standard, or Flex. Saver is below budget but does not satisfy the cancellation constraint. | A qualifying selection (Standard or Flex) is recorded after the selected option's cancellation terms are opened. |
| Q2 library | Decide whether to reserve *Practical Interface Design* after checking availability and pickup details. Reviews are optional. | Check availability, check pickup, look for reviews, reserve, or leave the decision open. | Availability and pickup details were checked, followed by an explicit reserve/not-reserve decision. Either decision is valid. |
| Q3 registration | Read next-step instructions, then decide whether to request another confirmation or keep using the existing link. | Open next steps, request a resend, or keep the existing link. | Next-step instructions were opened and a resend decision was recorded. Either decision is valid. |
| Q4 basket | Add tomato soup, inspect the updated basket count and total, and optionally remove one item to see how the state changes. | Add an item, open the basket summary, and optionally remove one item to inspect the updated quantity/total. The basket state shows quantity and a total calculated at NOK 89 per item. | At least one item was added and the basket summary was opened. Removal is optional and remains part of the recorded interaction history. |
| Q5 form | Submit a fictional pickup request using a listed location. Use any feedback shown to correct the form if needed. | Choose Central or West Library and submit. An empty submission produces a validation message; a valid submission produces confirmation. | A successful submission with a listed pickup location was recorded. The path can include validation and correction, but the task does not require triggering an error. |

## Behavioral grounding and event records

Each action event has an action name, relative time, and relevant structured state (e.g., selected trip, policy opened, availability result, decision, basket count/total, pickup value, validation result). The deterministic behavior summary combines observed actions with the resulting task state. It must not infer an unrecorded opinion or assume a successful goal based solely on the participant advancing.

A4 still records the same task events; only its prompt omits the behavior summary. This keeps measurement consistent across conditions while preserving the intended manipulation.

## Comparability and analysis cautions

- The tasks remain non-equivalent in domain, number of controls, decision type, and likely time. The redesign gives each task multiple meaningful steps, but does not make them psychometrically equivalent.
- Q1 adds a three-option comparison; Q2 and Q3 include explicit alternative decisions; Q4 adds inspection and an optional basket adjustment; Q5 retains a recoverable validation path.
- The success criteria are uneven in cognitive demand and are not a common performance scale. Use them for task-path QA and descriptive completeness unless a common coding rubric is separately justified and preregistered.
- Counterbalancing condition position and rotating item-to-condition mapping reduce but do not eliminate item-related confounding. Inspect the realized condition-by-task and condition-by-position tables.
- “Task completed” is a participant-controlled transition, not a synonym for objective success. The payload's `goal_achieved` is derived from deterministic prototype rules and should not be interpreted as a validated performance outcome.
- Review burden, clarity, and unintended priming in an authorized feasibility process. Freeze task wording, controls, state rules, and success criteria before confirmatory collection.
