"""Publication figures for the course report (rerunnable; nothing data-specific).

Usage (from the project root):
    .venv/Scripts/python -m analysis.report_figures
    .venv/Scripts/python analysis/report_figures.py --input X.csv --outdir Y

Outcome definitions come from analysis.analysis_template (response_table /
derive_participation). Figures are descriptive only; no inferential claims.
"""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analysis.analysis_template import (  # noqa: E402
    CONDITIONS,
    RATING_MEASURES,
    derive_participation,
    load_events,
    response_table,
)

DEFAULT_INPUT = "outputs/real/study_events_completed.csv"
DEFAULT_OUTDIR = "outputs/real/figures"

TASKS = {
    "Q1": "Q1 booking",
    "Q2": "Q2 library",
    "Q3": "Q3 registration",
    "Q4": "Q4 basket",
    "Q5": "Q5 form",
}
COND_DESC = {
    "A0": "full design",
    "A1": "reduced task context",
    "A2": "no self-input priority",
    "A3": "neutral wait",
    "A4": "no behaviour summary",
}
# key, label, fill (Okabe-Ito based; distinct lightness for greyscale), hatch
PATTERNS = [
    ("self_text_only", "Text only", "#0072B2", ""),
    ("both", "Both", "#00334E", ""),
    ("suggestions_only", "Suggestions only", "#E69F00", "///"),
    ("neither", "Neither", "#E6E6E6", ""),
]
INK = "#222222"
MUTED = "#595959"
GRID = "#D0D0D0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "svg.fonttype": "none",
        "hatch.linewidth": 0.6,
    }
)


def save(fig, outdir, name):
    for ext in ("png", "svg"):
        fig.savefig(outdir / f"{name}.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def cond_label(c):
    return f"{c} {COND_DESC.get(c, '')}".strip()


def conds_present(data):
    return [c for c in CONDITIONS if c in set(data["condition_code"])]


def fig_patterns(data, outdir):
    conds = conds_present(data)
    fig, ax = plt.subplots(figsize=(6.3, 0.55 * len(conds) + 1.5))
    ns = {c: int((data["condition_code"] == c).sum()) for c in conds}
    for i, c in enumerate(conds):
        sub = data[data["condition_code"] == c]["participation_pattern_derived"]
        left = 0.0
        for key, _, colour, hatch in PATTERNS:
            p = float((sub == key).mean()) if len(sub) else 0.0
            if p <= 0:
                continue
            ax.barh(i, p, left=left, height=0.62, color=colour, hatch=hatch,
                    edgecolor="white", linewidth=1.5)
            if p >= 0.08:
                dark = key in ("both", "self_text_only")
                box = dict(fc="white", ec="none", pad=1.2, alpha=0.85) if key == "suggestions_only" else None
                ax.text(left + p / 2, i, f"{round(p * 100)}%", ha="center", va="center",
                        fontsize=8, color="white" if dark else INK, bbox=box)
            left += p
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([f"{cond_label(c)}\n(n = {ns[c]})" for c in conds], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ticks = np.linspace(0, 1, 5)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{int(v * 100)}%" for v in ticks])
    ax.set_xlabel("Share of responses in condition")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Response pattern by condition", loc="left", fontsize=10, fontweight="bold")
    ax.legend(handles=[Patch(fc=c, ec="white", hatch=h, label=l) for _, l, c, h in PATTERNS],
              ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False, fontsize=8,
              handlelength=1.4, columnspacing=1.2)
    save(fig, outdir, "fig1_response_patterns")


def tidy_ratings(data):
    rows = []
    for m in RATING_MEASURES:
        col = "outcome_ratings." + m
        if col not in data:
            continue
        vals = pd.to_numeric(data[col], errors="coerce")  # "NA" -> NaN (excluded)
        rows.append(pd.DataFrame({"measure": m, "condition_code": data["condition_code"],
                                  "participant_code": data["participant_code"], "value": vals}))
    out = pd.concat(rows, ignore_index=True)
    return out.dropna(subset=["value"])


def fig_ratings(data, outdir):
    long = tidy_ratings(data)
    conds = conds_present(data)
    measures = [m for m in RATING_MEASURES if m in set(long["measure"])]
    ncol = 3
    nrow = int(np.ceil((len(measures) + 1) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(6.5, 2.55 * nrow), sharey=True)
    axes = np.atleast_1d(axes).ravel()
    rng = np.random.default_rng(0)
    for ax, m in zip(axes, measures):
        sub = long[long["measure"] == m]
        for i, c in enumerate(conds):
            v = sub.loc[sub["condition_code"] == c, "value"].to_numpy()
            if len(v) == 0:
                continue
            x = i + rng.uniform(-0.2, 0.2, len(v))
            y = v + rng.uniform(-0.08, 0.08, len(v))
            ax.scatter(x, y, s=14, facecolor="#7FB6DC", edgecolor="#0072B2", linewidth=0.6,
                       alpha=0.8, zorder=2)
            ax.hlines(v.mean(), i - 0.34, i + 0.34, color=INK, linewidth=2.2, zorder=3)
        ax.set_ylim(0.5, 7.5)
        ax.set_yticks(range(1, 8))
        ax.set_xlim(-0.6, len(conds) - 0.4)
        ax.set_xticks(range(len(conds)))
        ns = [int((sub["condition_code"] == c).sum()) for c in conds]
        ax.set_xticklabels([f"{c}\nn={n}" for c, n in zip(conds, ns)], fontsize=7)
        ax.yaxis.grid(True, color=GRID, linewidth=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.set_title(m.capitalize(), loc="left", fontsize=9, fontweight="bold")
        ax.tick_params(length=2)
    for ax in axes[len(measures):]:
        ax.axis("off")
    for k in range(nrow):
        axes[k * ncol].set_ylabel("Rating (1-7)")
    if len(measures) < len(axes):
        key = axes[len(measures)]
        key.scatter([], [], s=14, facecolor="#7FB6DC", edgecolor="#0072B2", label="Individual rating")
        key.plot([], [], color=INK, linewidth=2.2, label="Condition mean")
        key.legend(loc="center left", frameon=False, fontsize=8)
        key.text(0, 0.18, "N/A answers excluded,\nso n differs by item.", transform=key.transAxes,
                 fontsize=7.5, color=MUTED, va="top")
    fig.suptitle("Experience ratings by condition", x=0.01, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save(fig, outdir, "fig2_experience_ratings")
    return long


def fig_participation(data, outdir):
    conds = conds_present(data)
    tasks = [t for t in TASKS if t in set(data["item_id"])] + sorted(
        t for t in set(data["item_id"]) if t not in TASKS)
    n = np.zeros((len(conds), len(tasks)), dtype=int)
    k = np.zeros((len(conds), len(tasks)), dtype=int)
    for i, c in enumerate(conds):
        for j, t in enumerate(tasks):
            s = data[(data["condition_code"] == c) & (data["item_id"] == t)]["rationale_participation_derived"]
            n[i, j], k[i, j] = len(s), int(s.sum())
    rate = np.where(n > 0, k / np.maximum(n, 1), np.nan)
    cmap = LinearSegmentedColormap.from_list("seq", ["#F2F7FB", "#9CC5E3", "#0072B2", "#00334E"])
    fig, ax = plt.subplots(figsize=(6.3, 0.5 * len(conds) + 1.6))
    ax.imshow(np.ma.masked_invalid(rate), cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(conds)):
        for j in range(len(tasks)):
            if n[i, j] == 0:
                ax.text(j, i, "-", ha="center", va="center", color=MUTED)
                continue
            dark = rate[i, j] > 0.55
            ax.text(j, i, f"{k[i, j]}/{n[i, j]}\n{round(rate[i, j] * 100)}%", ha="center",
                    va="center", fontsize=8, color="white" if dark else INK)
    ax.set_xticks(range(len(tasks)))
    ax.set_xticklabels([TASKS.get(t, t).replace(" ", "\n", 1) for t in tasks], fontsize=7.5)
    ax.set_yticks(range(len(conds)))
    ax.set_yticklabels([cond_label(c) for c in conds], fontsize=7.5)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-0.5, len(tasks)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(conds)), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    ax.set_title("Participation by condition and task", loc="left", fontsize=10,
                 fontweight="bold", pad=34)
    ax.set_xlabel("Cell: responses with participation / responses, and percentage",
                  fontsize=7.5, color=MUTED, labelpad=6)
    save(fig, outdir, "fig3_participation_by_task")
    return n, k, tasks, conds


def main():
    ap = argparse.ArgumentParser(description="Make report figures and captions.")
    ap.add_argument("--input", default=DEFAULT_INPUT)
    ap.add_argument("--outdir", default=DEFAULT_OUTDIR)
    a = ap.parse_args()
    outdir = Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    data = derive_participation(response_table(load_events(a.input)))
    if data.empty:
        sys.exit("No response rows found in input.")
    n_part = data["participant_code"].nunique()
    n_resp = len(data)

    fig_patterns(data, outdir)
    long = fig_ratings(data, outdir)
    n, k, tasks, conds = fig_participation(data, outdir)

    def rng(v):
        lo, hi = int(v.min()), int(v.max())
        return str(lo) if lo == hi else f"{lo}-{hi}"

    counts = data["participation_pattern_derived"].value_counts()

    def cnt(key):
        return int(counts.get(key, 0))

    per_item = long.groupby("measure")["value"].size()
    rng_txt = ", ".join(f"{m} {int(per_item.get(m, 0))}" for m in RATING_MEASURES)
    n_ratings = n_resp * len(RATING_MEASURES)
    na_total = n_ratings - int(per_item.sum())
    per_cond = data.groupby("condition_code").size()
    cells = n[n > 0]
    cap = (
        "# Figure captions\n\n"
        f"Generated by `analysis/report_figures.py` from `{a.input}`: {n_part} participants, "
        f"{n_resp} responses (one per participant per condition).\n\n"
        f"**Figure 1.** Share of responses by participation pattern in each condition (A0-A4; "
        f"{rng(per_cond)} responses per condition, n = {n_resp} in total): "
        f"text only {cnt('self_text_only')}, suggestions only {cnt('suggestions_only')}, "
        f"both {cnt('both')}, neither {cnt('neither')}. \"Text only\" means the final response "
        "contained typed text and no suggestion was selected; it does not prove unaided authorship, "
        "because participants could have edited wording after suggestions were shown.\n\n"
        f"**Figure 2.** Participants' individual 1-7 ratings (dots) and the per-condition mean (bar) "
        f"for agency, authenticity, helpfulness, influence and effort, n = {n_resp} responses from "
        f"{n_part} participants; \"N/A\" answers ({na_total} of {n_ratings} item ratings) are excluded, "
        f"so the number of ratings per item varies (all conditions pooled: {rng_txt}; "
        "per-condition n is shown under each axis). Means use every available rating, so they can "
        "differ from the complete-case means in the results report's Friedman table.\n\n"
        "**Figure 3.** Number of responses with rationale participation (typed final text or a "
        "selected suggestion) out of all responses, and the percentage, for each condition and task "
        "(Q1 booking, Q2 library, Q3 registration, Q4 basket, Q5 form); "
        f"n = {n_resp} responses, with {rng(cells)} per cell.\n"
    )
    (outdir / "captions.md").write_text(cap, encoding="utf-8")
    print(f"{n_part} participants, {n_resp} responses; wrote figures to {outdir}")


if __name__ == "__main__":
    main()
