# Task bank review: goals, actions and comparability risks

## Shared principles

All tasks use fictional interfaces and no personal identifiers. Instructions tell users what to inspect or decide without implying a desired Likert rating. The “Done with task” button marks a transition chosen by the participant; it is not an objective task-success measure. Action counts are descriptive only unless a coding rule is preregistered.

| Task | Goal displayed in the UI | Actions available/logged | Comparability risk |
|---|---|---|---|
| Q1 booking | Inspect total trip price and cancellation policy; booking summary is optional. | Show total, view cancellation, continue to booking. | Two key information panels plus a third optional navigation action. |
| Q2 library | Check availability and pickup details, optionally inspect reviews, then decide whether there is enough information to reserve. | Check availability, check pickup, check reviews, reserve. | More choices than other tasks; decision threshold is subjective and no explicit decline action exists. |
| Q3 registration | Find next-step instructions; resending the fictional confirmation is optional. | Open next steps, resend confirmation. | Relatively simple procedural task with one key information panel. |
| Q4 basket | Add tomato soup, then inspect the count and visible feedback. | Add to basket. | Only one logged action; no confirmation toast is intentionally shown. |
| Q5 form | Choose a pickup location and submit; observe any required-field feedback. | Select pickup, submit, validation error. | Includes a form field and validation path, unlike the other tasks. |

## How to interpret comparability

- The five tasks are not psychometrically equivalent. Their action opportunities, ambiguity, surface features and likely duration differ.
- Ten Williams-style condition orders balance condition position and first-order transitions; rotating task-condition mapping helps distribute item-specific variance. Check the realized condition-by-task and condition-by-position tables.
- The candidate GEE includes condition, task and trial-position terms. The paired McNemar method is a sensitivity analysis and does not adjust for task/position; interpret differences between approaches transparently.
- “Task completed” means the participant chose to advance, not that the goal was achieved. Do not use action count as competence or task success unless a separate rubric is defined and justified.
- Review comprehension and burden during any permitted feasibility pilot. Version and freeze any changed task bank before confirmatory collection.
