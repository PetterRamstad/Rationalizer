# Condition matrix (design version 0.3)

This is a proposed operationalization inspired by Shih et al. (2026), not a reproduction of original prompts or source code. Freeze prompts and model configuration before preregistration.

| Condition | Context richness | Behavior notes | Self-input priority | Pre-generation reflection | Intended contrast |
|---|---|---|---|---|---|
| A0 Full Rationalizer | Rich | Included | Explicit priority | Mandatory 15 seconds | Reference |
| A1 Reduced context | Minimal item context retained | Included | Explicit priority | Mandatory 15 seconds | A0 vs A1 estimates the effect of the additional task/scenario context |
| A2 No self-input prioritization | Rich | Included | Own input without special priority | Mandatory 15 seconds | A0 vs A2 estimates the effect of the explicit priority instruction |
| A3 No mandatory reflection | Rich | Included | Explicit priority | 0 seconds, generate immediately | A0 vs A3 estimates the effect of the required delay |
| A4 No behavioral grounding | Rich | Omitted | Explicit priority | Mandatory 15 seconds | A0 vs A4 estimates the effect of supplying behavioral notes |

## Invariants

All conditions retain the current item, rating, scale labels, and participant's initial explanation. The initial explanation is collected before any suggestions. Keep model, model revision, generation settings, number of candidates, and UI the same across conditions. A1 removes only added task context; A4 removes only behavioral notes.

## Interpretation cautions

- Five conditions: one reference plus four ablations.
- A0-versus-ablation effects estimate the effect of each operationalized component in this implementation and task bank.
- Counterbalance condition order and item mapping. Each participant should see matched but non-identical items.
- A3 manipulates an enforced delay before generation, not a guarantee of cognitive reflection. The delay may also affect patience or workload.
- A2 changes a prompt instruction rather than removing the participant's text. A model may still prioritize the text implicitly.
- A4 cannot establish that behavior notes help across domains; results depend on note quality and relevance.
