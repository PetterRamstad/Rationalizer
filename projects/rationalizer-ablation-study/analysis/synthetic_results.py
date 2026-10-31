"""Summarize synthetic questionnaire outputs and create easy-to-read visual reports.

Example:
  python -m analysis.synthetic_results --input outputs/synthetic/synthetic_responses_....csv --output-dir outputs/synthetic/report
Requires pandas and matplotlib (install with pip install matplotlib).
"""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

def analyze(input_path: Path, output_dir: Path) -> dict[str, Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    df = pd.read_csv(input_path)
    required = {"participant_id", "condition", "rating", "completion_outcome"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Input is missing required columns: {sorted(missing)}")
    output_dir.mkdir(parents=True, exist_ok=True)
    condition_order = ["A0", "A1", "A2", "A3", "A4"]
    df["completion_outcome"] = df["completion_outcome"].astype(str).str.lower().map({"true": True, "false": False, "1": True, "0": False})
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    summary = df.groupby("condition", observed=False).agg(
        responses=("participant_id", "size"), unique_personas=("participant_id", "nunique"),
        mean_rating=("rating", "mean"), sd_rating=("rating", "std"),
        combined_participation_rate=("completion_outcome", "mean"),
    ).reindex(condition_order).reset_index()
    experience_keys = ["agency", "authenticity", "helpfulness", "influence", "effort"]
    experience_columns = [f"outcome_ratings.{key}" for key in experience_keys]
    available_experience = [column for column in experience_columns if column in df.columns]
    if available_experience:
        for column in available_experience:
            df[column] = pd.to_numeric(df[column], errors="coerce")
        experience_summary = df.groupby("condition", observed=False)[available_experience].mean()
        experience_summary = experience_summary.rename(
            columns={f"outcome_ratings.{key}": f"mean_{key}" for key in experience_keys}
        )
        summary = summary.merge(experience_summary, left_on="condition", right_index=True, how="left")
    summary.to_csv(output_dir / "condition_summary.csv", index=False)
    summary.to_markdown(output_dir / "condition_summary.md", index=False, floatfmt=".3f")

    # 1: Ratings distribution, showing every Likert category.
    rating_counts = pd.crosstab(df["condition"], df["rating"]).reindex(condition_order).fillna(0)
    ax = rating_counts.plot(kind="bar", stacked=True, figsize=(9, 5))
    ax.set(title="Rating distribution by condition", xlabel="Experiment condition", ylabel="Number of responses")
    ax.legend(title="Rating", bbox_to_anchor=(1.02, 1), loc="upper left")
    ax.tick_params(axis="x", rotation=0)
    plt.tight_layout(); plt.savefig(output_dir / "rating_distribution.png", dpi=160); plt.close()

    # 2: Participation and completion rates side-by-side.
    rates = summary.set_index("condition")[["combined_participation_rate"]]
    ax = rates.plot(kind="bar", figsize=(9, 5), ylim=(0, 1), legend=False)
    ax.set(title="Combined rationale participation", xlabel="Experiment condition", ylabel="Proportion of synthetic trials")
    ax.tick_params(axis="x", rotation=0)
    plt.tight_layout(); plt.savefig(output_dir / "participation_completion.png", dpi=160); plt.close()

    # 3: Per-person ratings to reveal whether averages hide variation.
    pivot = df.pivot_table(index="participant_id", columns="condition", values="rating", aggfunc="mean")
    pivot = pivot.reindex(columns=condition_order)
    ax = pivot.T.plot(marker="o", alpha=0.45, figsize=(10, 5), legend=False)
    ax.set(title="Ratings across conditions for each synthetic persona", xlabel="Experiment condition", ylabel="Mean rating (1-7)", ylim=(1, 7))
    ax.set_xticks(range(len(condition_order)), condition_order)
    plt.tight_layout(); plt.savefig(output_dir / "persona_rating_profiles.png", dpi=160); plt.close()

    # 4: Compact visual of mean ratings and standard deviation.
    ax = summary.plot(x="condition", y="mean_rating", yerr="sd_rating", kind="bar", figsize=(8, 5), legend=False, capsize=4)
    ax.set(title="Average rating by condition (± 1 SD)", xlabel="Experiment condition", ylabel="Mean rating (1-7)", ylim=(1, 7))
    ax.tick_params(axis="x", rotation=0); plt.tight_layout(); plt.savefig(output_dir / "mean_rating_spread.png", dpi=160); plt.close()

    # Secondary experience ratings are distinct from the task-specific rating.
    experience_chart = None
    experience_mean_columns = [f"mean_{key}" for key in experience_keys if f"mean_{key}" in summary.columns]
    if experience_mean_columns:
        ax = summary.set_index("condition")[experience_mean_columns].plot(kind="line", marker="o", figsize=(10, 5), ylim=(1, 7))
        ax.set(title="Synthetic post-trial experience ratings by condition", xlabel="Experiment condition", ylabel="Mean rating (1-7)")
        ax.legend([column.removeprefix("mean_").title() for column in experience_mean_columns], loc="best")
        ax.tick_params(axis="x", rotation=0)
        plt.tight_layout()
        experience_chart = "experience_ratings.png"
        plt.savefig(output_dir / experience_chart, dpi=160)
        plt.close()

    # Self-contained HTML landing page links charts and calls out synthetic-data caveats.
    charts = [("Task-specific rating distribution", "rating_distribution.png"), ("Combined rationale participation", "participation_completion.png"), ("Persona task-rating profiles", "persona_rating_profiles.png"), ("Average task rating and spread", "mean_rating_spread.png")]
    if experience_chart:
        charts.append(("Post-trial experience ratings", experience_chart))
    cards = "\n".join(f'<section><h2>{title}</h2><img src="{filename}" alt="{title}"></section>' for title, filename in charts)
    html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Synthetic participant report</title><style>body{{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#202124}}section{{margin:2rem 0}}img{{max-width:100%;height:auto;border:1px solid #ddd;border-radius:8px}}.warning{{padding:1rem;background:#fff4d6;border-left:4px solid #b7791f}}</style><h1>Synthetic participant analysis</h1><p class="warning"><strong>Interpretation:</strong> These are LLM-generated fictional responses, not human participant data. Charts describe the model simulation only and do not validate human behavior or establish Rationalizer effectiveness.</p><p>Input: {input_path.name} | Rows: {len(df)} | Unique personas: {df["participant_id"].nunique()}</p><h2>Condition summary</h2>{summary.to_html(index=False, float_format=lambda x: f"{x:.3f}")}{cards}</html>'''
    html_path = output_dir / "index.html"
    html_path.write_text(html, encoding="utf-8")
    return {"summary": output_dir / "condition_summary.csv", "html": html_path,
            "ratings": output_dir / "rating_distribution.png", "rates": output_dir / "participation_completion.png",
            "profiles": output_dir / "persona_rating_profiles.png", "spread": output_dir / "mean_rating_spread.png",
            **({"experience": output_dir / "experience_ratings.png"} if experience_chart else {})}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/synthetic/report"))
    args = parser.parse_args()
    if not args.input.is_file(): parser.error(f"Input file not found: {args.input}")
    paths = analyze(args.input, args.output_dir)
    for label, path in paths.items(): print(f"{label}: {path}")

if __name__ == "__main__": main()
