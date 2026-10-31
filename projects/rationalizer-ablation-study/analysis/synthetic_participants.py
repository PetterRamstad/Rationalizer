"""CLI for LLM-powered synthetic participants.

Run from projects/rationalizer-ablation-study:
  python -m analysis.synthetic_participants --config study/synthetic_questionnaire.example.json --n 5
Requires Ollama running locally and the model pulled with `ollama pull qwen2.5:7b`.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from analysis.synthetic_simulation.llm_client import OllamaClient
from analysis.synthetic_simulation.runner import run_simulation, write_outputs

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="JSON questionnaire/config file")
    parser.add_argument("--n", type=int, default=5, help="Number of synthetic personas")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--model", default=None, help="Ollama model tag")
    parser.add_argument("--output-dir", default="outputs/synthetic")
    args = parser.parse_args()
    if args.n < 1:
        parser.error("--n must be at least 1")
    config_path = Path(args.config)
    if not config_path.is_file():
        parser.error(f"Config file not found: {config_path}")
    config = json.loads(config_path.read_text(encoding="utf-8"))
    client = OllamaClient(model=args.model)
    print(f"Running {args.n} personas across five conditions using {client.model}...")
    rows, errors = run_simulation(config, args.n, args.seed, client)
    paths = write_outputs(rows, errors, args.output_dir)
    print(f"Valid responses: {len(rows)} | failed calls: {len(errors)}")
    for path in paths:
        print(f"Wrote: {path}")
    if errors:
        print("Inspect the errors JSON. Failed calls were not fabricated as responses.")
    if not rows:
        raise SystemExit("No valid responses were generated.")

if __name__ == "__main__":
    main()
