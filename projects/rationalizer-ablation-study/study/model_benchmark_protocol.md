# Local Llama benchmark protocol (synthetic only)

## Candidate set and decision ownership

Compare exact Ollama tags llama3.2:3b and llama3.1:8b on the same synthetic case set and all five condition prompts. These are candidates, not a committed choice. The benchmark checks exact installed tags and does not silently substitute a similar name. The researcher selects the exact model tag and freezes settings after reviewing results.

Hardware reported: NVIDIA RTX 4070 with 12 GB VRAM and 32 GB RAM. File size alone does not guarantee runtime fit or adequate throughput; benchmark the actual local setup.

## Run

Start Ollama and install the exact candidate tags to test, then from the study project directory run:

    python -m analysis.model_benchmark --models llama3.2:3b llama3.1:8b --cases-per-condition 2 --output-prefix analysis/model_benchmark

The script uses the application's prompt builder/parser, verifies static condition manipulation, requests JSON output through the local /api/chat endpoint, and records latency, valid JSON, exactly-three-nonempty compliance, normalized distinctness and failures. It emits per-call CSV, synthetic-output JSON and a summary JSON.

## Review checklist

- Exact tag availability and runtime stability.
- Valid JSON with exactly three non-empty rationale strings.
- Distinctness and non-redundancy of candidates.
- A1 omits added task context; A2 lacks the explicit self-input-priority instruction but retains self-input; A4 omits the behavior summary; shared fields remain stable.
- No invented interaction events, unsupported personal experience or fabricated facts.
- Neutrality across positive, neutral and negative rating examples.
- Median and p95 latency plus output/failure rates.
- Manually review synthetic outputs in shuffled order; automatic metrics are only triage aids.

Benchmarking is synthetic engineering validation, not a human pilot or study evidence. Do not tune on participant outcomes. Freeze the chosen exact tag, Ollama/model version, generation settings, prompt version and item bank before collecting human data. The app's mock generator remains the CI default.
