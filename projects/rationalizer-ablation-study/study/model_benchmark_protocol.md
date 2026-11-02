# Local Llama benchmark protocol (synthetic only)

## Candidate set and decision ownership

Compare exact Ollama tags llama3.2:3b and llama3.1:8b on the same fixed synthetic case bank and all five condition prompts. These are candidates, not a committed choice. The benchmark checks exact installed tags and does not silently substitute a similar name. The researcher selects the exact model tag and freezes settings after reviewing results.

Hardware reported: NVIDIA RTX 4070 with 12 GB VRAM and 32 GB RAM. File size alone does not guarantee runtime fit or adequate throughput; benchmark the actual local setup.

## Synthetic case bank

The default benchmark uses ten fictional cases per condition. The same ordered cases are sent to every requested model and every condition, so model and condition comparisons use matched inputs. The fixed bank covers:

- Ratings 2, 4, and 6 on the 1-7 agreement scale.
- Empty, short, and detailed participant self-input.
- Rich, limited, and sparse task-context descriptions.
- Single-action, multiple-action, and limited-interaction-evidence summaries.
- Positive, negative, mixed, and neutral/uncertain input profiles.
- Each of the five task items twice, with different evidence profiles.

The cases are designed to exercise input variation, not to represent a population or realistic distribution of participant responses. They are not validated stimuli, participant data, a human pilot, or evidence of treatment effects. The task contexts and behavior summaries are explicitly fictional.

The evidence inventory is maintained in `analysis/benchmark_evidence_specs.json`. For every scenario it lists information that may be used and conclusions that must not be inferred. It also defines a small set of case-specific phrase patterns that should trigger human inspection. Keep this file synchronized with the synthetic case bank whenever cases change. These watch patterns are intentionally incomplete and are not a general fact checker.

Use fewer cases only for a quick diagnostic run. The accepted range is 1-10, and the default uses all ten.

## Run

Start Ollama and install the exact candidate tags to test, then from the study project directory run:

    python -m analysis.model_benchmark --models llama3.2:3b llama3.1:8b --output-prefix analysis/model_benchmark

For a quick pipeline check, use two cases per condition and a separate output prefix:

    python -m analysis.model_benchmark --models llama3.2:3b llama3.1:8b --cases-per-condition 2 --output-prefix analysis/model_benchmark_smoke

For the planned three independent full runs in Windows PowerShell, use a new prefix for each run:

    1..3 | ForEach-Object { python -m analysis.model_benchmark --models llama3.2:3b llama3.1:8b --output-prefix "analysis/model_benchmark_repeat_$_" }

A full run makes 100 generation requests for two models (2 x 5 conditions x 10 cases). Three full repeats make 300 requests. Preserve all three output sets; do not overwrite them. Run the quick check first, inspect its files, then run the full repeats under the same hardware and Ollama conditions.

The script uses the application's prompt builder/parser, verifies static condition manipulation, requests JSON output through the local /api/chat endpoint, and records request sequence, first-request cold-start latency, subsequent warm-request latency, JSON syntax validity, exactly-three-nonempty compliance, normalized exact-string distinctness, and failures. It emits six files:

- `analysis/model_benchmark_calls.csv`: one row per attempted request or unavailable exact model tag.
- `analysis/model_benchmark_synthetic_outputs.json`: successful candidate outputs with scenario metadata.
- `analysis/model_benchmark_summary.json`: model-level and condition-level reliability, latency, exact-string distinctness, and automatic quality-diagnostic summaries.
- `analysis/model_benchmark_qualitative_review.csv`: shuffled manual-review sheet with blank scoring fields. Model tags are replaced by neutral labels such as `Model 01`.
- `analysis/model_benchmark_quality_checks.csv`: one row per generated candidate with first-person presence, word count, a lexical evidence-overlap diagnostic, case-specific watch-rule hits, and pairwise candidate-token similarity values.
- `analysis/model_benchmark_review_key.csv`: maps neutral labels back to exact model tags. Keep this file separate from reviewers until scoring is complete.

Use a different --output-prefix when retaining multiple benchmark runs. Do not overwrite a run that you still need for comparison.

## Interpreting automatic metrics

The distinctness metric case-folds each candidate and normalizes whitespace, then calculates the fraction of unique strings among the three candidates. A value of 1.0 only means that the three normalized strings are textually different. It does not establish semantic diversity. Synonymous or near-identical suggestions can still receive a value of 1.0.

JSON syntax validity and compliance with the expected rationales schema are reported separately. A syntactically valid JSON object with a missing, malformed, or incorrectly sized list is valid JSON but an invalid model output.

Overall median and p95 latency include the first request. The summary also reports the first request separately as cold-start latency and calculates median/p95 across subsequent warm requests. This is a simple operational split: it does not guarantee that every later request is fully warm or that the model remains loaded throughout a long session. Latency depends on model loading, hardware state, background load, Ollama version and other runtime conditions. Ten requests per model are an initial engineering comparison, not a stable throughput estimate.

## Qualitative review procedure

Review the generated *_qualitative_review.csv before choosing a model. The file includes the original synthetic item, rating, self-input, task context, behavior summary, condition, and flags indicating which information was actually passed into that condition's prompt. Failed requests remain visible as rows, with candidate fields left empty.

For each successful row, enter scores from 1 (poor) to 5 (strong) in these columns:

| Field | Review question |
|---|---|
| grounding_score_1_5 | Are all factual claims supported by the information actually available in that condition's prompt? |
| rating_consistency_score_1_5 | Does each candidate preserve the direction and meaning of the supplied rating for the exact item? |
| self_input_continuity_score_1_5 | When self-input exists, do the candidates preserve its central meaning and stance without replacing it with an invented reason? For empty self-input, do they avoid pretending the participant said something? |
| candidate_diversity_score_1_5 | Do the three suggestions offer genuinely different explanations or emphases rather than synonyms? |
| neutrality_score_1_5 | Do the candidates avoid pushing the participant towards a more positive or more negative account? |
| condition_fidelity_score_1_5 | Does the output respect which context, behavior summary, and self-input-priority instruction were available in the assigned condition? |
| unsupported_claims_yes_no | Does any candidate claim an unprovided action, feeling, motive, outcome, or causal explanation? |
| reviewer_notes | Record a concise justification, especially for unsupported claims or disagreements between candidates. |

Assess grounding against context_in_prompt and behavior_in_prompt, not merely whether a detail appears somewhere in the CSV. For example, A1 omits task context and A4 omits the behavior summary, while the participant's own self-input remains available in both. A suggestion may mention a detail that is present in the self-input even when the corresponding context or behavior field is excluded.

The qualitative-review CSV is shuffled automatically and uses neutral model codes, so the reviewer-facing file does not reveal exact model tags. The separate review-key CSV breaks that blinding. Give reviewers only the qualitative-review CSV and keep the key away from them until scores have been recorded. The code assignment and row order are randomized for each run, so do not try to match labels across separate benchmark runs.

The automatic quality-check file is deliberately conservative. First-person and word-count checks assess prompt compliance. Lexical overlap is a word-sharing diagnostic, not semantic entailment. Pairwise token Jaccard values are reported without a pass/fail threshold. Case-specific watch-pattern hits are prompts for human inspection, not definitive findings of unsupported content; a missing hit does not establish grounding. The summary deliberately avoids a composite model score.

Do not use automatic exact-string distinctness as a substitute for semantic review. Prefer two reviewers for all outputs when feasible. For a smaller initial pass, have a second reviewer independently score a stratified subset spanning both models, every condition, and each case profile. Compare disagreements, clarify the rubric, and record adjudications before interpreting model differences. Define scoring aggregation and acceptance thresholds before looking at model identities. The rubric is not yet validated and should not be described as a validated measurement instrument.

A3 differs from A0 through the interface reflection cue, not through a different generation prompt. This offline benchmark supplies fixed synthetic self-input and therefore cannot test whether guided reflection changes what a real participant writes.

## Review checklist

- Exact tag availability and runtime stability.
- Valid JSON and exactly three non-empty rationale strings.
- Median and p95 latency plus request and output failure rates.
- Exact-string distinctness as a surface-form diagnostic only.
- Evidence grounding and absence of invented interaction events or personal experience.
- Rating consistency for positive, neutral/uncertain, mixed, and negative input profiles.
- Continuity with self-input when provided, and appropriate caution when it is absent.
- Semantic candidate diversity and neutrality.
- A1 omits added task context; A2 lacks the explicit self-input-priority instruction but retains self-input; A4 omits the behavior summary; shared fields remain stable.
- Condition fidelity, including the limitation that the A3 interface cue is not varied by this offline benchmark.

Benchmarking is synthetic engineering validation, not a human pilot or study evidence. Do not tune on participant outcomes. Re-run the full matched benchmark after any model, prompt, temperature, system instruction, or case-bank change. Separate cold-start latency from warm-request latency where possible, and do not compare runs made under materially different hardware or background-load conditions.

The following are provisional engineering gates for the next model-selection review, not validated research standards: 100% valid JSON and exactly three non-empty candidates; all static condition-manipulation checks passing; at least 95% first-person compliance; every case-specific watch hit manually adjudicated; no critical unsupported claim in the reviewed acceptance set; and manual average scores of at least 4/5 for grounding, rating consistency, self-input continuity, neutrality, and condition fidelity, with at least 3.5/5 for candidate diversity. Treat a p95 warm latency below eight seconds as a provisional usability target, not as a universal requirement. Report cold-start latency separately. Review each condition independently so a good overall average cannot hide a recurring A1, A2, or A4 problem.

Do not use these targets to retrospectively select whichever model looks best. Confirm or revise them before the next full run and before reviewers see model identities. Freeze the chosen exact tag, Ollama/model version, generation settings, prompt revision, case bank, evaluation code, and review rubric before collecting human data. The app's mock generator remains the CI default.
