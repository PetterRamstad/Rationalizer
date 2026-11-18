"""Builds report/appendix/appendix_d.tex from the analysis functions (run from the project root)."""
import pandas as pd
from analysis.analysis_template import (CONDITIONS, derive_participation, detect_prompt_versions,
                                        fit_firth_logistic, load_events, paired_mcnemar_comparisons,
                                        response_table)
from analysis.results_report import rating_results

BS = chr(92)
EOL = BS + BS
SEED = 20261020


def f(x, d=2):
    """Format a number; negative values get a proper minus sign, tiny values three decimals."""
    if pd.isna(x):
        return "--"
    if 0 < abs(x) < 0.01:
        d = 3
    out = f"{x:.{d}f}"
    return "$-$" + out[1:] if out.startswith("-") else out


def p(x):
    s = f"{x:.3f}"
    return s[1:] if s.startswith("0") else s


def table(env, place, caption, label, colspec, header, rows, note=None):
    """Return a float in standard multi-line LaTeX layout."""
    lines = [
        BS + "begin{" + env + "}[" + place + "]",
        BS + "caption{" + caption + "}",
        BS + "label{" + label + "}",
        BS + "small",
        BS + "begin{tabular}{" + colspec + "}",
        BS + "toprule",
        header + " " + EOL,
        BS + "midrule",
    ]
    lines += [r + " " + EOL for r in rows]
    lines += [BS + "bottomrule", BS + "end{tabular}"]
    if note:
        lines += [BS + "par" + BS + "smallskip" + BS + "footnotesize " + note]
    lines += [BS + "end{" + env + "}", ""]
    return "\n".join(lines)


ev = load_events("outputs/real/study_events_completed.csv")
resp = response_table(ev)
r = derive_participation(resp)
out = []

out.append(BS + "section{Additional analysis output}\n" + BS + "label{app:analysis}\n")
out.append("All values were produced by the analysis scripts from the event export of the 15 complete "
           "sessions (75 trials).\n")
out.append(BS + "subsection{Design balance}\n")
out.append("Each condition was paired with each task exactly three times. Table~" + BS + "ref{tab:position} shows "
           "how often each condition appeared in each trial position, and Figure~" + BS + "ref{fig:part-task} "
           "shows participation by condition and task.\n")

r["pos"] = pd.to_numeric(r.trial_position) + 1
ct = pd.crosstab(r.condition_code, r.pos).reindex(CONDITIONS)
out.append(table("table", "H", "Number of trials per condition and trial position.", "tab:position",
                 "@{}lrrrrr@{}", "Condition & 1 & 2 & 3 & 4 & 5",
                 [c + " & " + " & ".join(str(v) for v in row) for c, row in ct.iterrows()]))

out.append("\n".join([
    BS + "begin{figure}[H]",
    BS + "centering",
    BS + "includegraphics[width=0.75" + BS + "linewidth]{figures/fig3_participation_by_task.png}",
    BS + "caption{Rationale participation by condition and task. Each cell shows participating trials out "
         "of all trials and the percentage.}",
    BS + "label{fig:part-task}",
    BS + "end{figure}", ""]))

mc, _ = paired_mcnemar_comparisons(resp, bootstrap_reps=4000, seed=SEED)
fi, _ = fit_firth_logistic(resp, bootstrap_reps=2000, seed=SEED)
rows = []
for (_, m), (_, q) in zip(mc.iterrows(), fi.iterrows()):
    rows.append(f"{m.ablation_condition} vs.{BS} A0 & {int(m.a0_only_discordant)} / {int(m.ablation_only_discordant)} & "
                f"{f(m.risk_difference_ablation_minus_a0)} [{f(m.risk_difference_bootstrap_ci_low)}, "
                f"{f(m.risk_difference_bootstrap_ci_high)}] & {f(m.p_holm_adjusted)} & "
                f"{f(q.odds_ratio_ablation_vs_a0)} [{f(q.odds_ratio_bootstrap_ci_low)}, "
                f"{f(q.odds_ratio_bootstrap_ci_high)}] & {f(q.p_penalised_lrt)} & {f(q.p_holm_adjusted)}")
out.append(BS + "subsection{Participation contrasts}\n")
out.append("Table~" + BS + "ref{tab:contrasts} gives the four planned contrasts for rationale participation, with the "
           "McNemar tests and the Firth-penalised regression side by side.\n")
out.append(table(
    "table", "H",
    "Planned contrasts for rationale participation. RD = risk difference (ablation minus A0) with participant-level "
    "bootstrap 95" + BS + "% CI. OR = Firth-penalised odds ratio (ablation vs." + BS + " A0) with bootstrap 95" + BS +
    "% CI. $p_{" + BS + "mathrm{Holm}}$ is adjusted across the four contrasts.",
    "tab:contrasts", "@{}lcccccc@{}",
    "Contrast & Discordant pairs & RD [95" + BS + "% CI] & McNemar $p_{" + BS + "mathrm{Holm}}$ & OR [95" + BS +
    "% CI] & Penalised LRT $p$ & LRT $p_{" + BS + "mathrm{Holm}}$",
    rows, note="Discordant pairs: participants who gave a rationale in A0 only / in the ablation only."))

om, pc = rating_results(r)
rows = []
for _, x in pc.iterrows():
    contrast = x.contrast.replace(" vs ", " vs." + BS + " ")
    rows.append(f"{x.measure} & {contrast} & {int(x.n)} & {f(x.mean_difference)} & {p(x.p_unadjusted)} & "
                f"{p(x.p_holm_within_measure)}")
out.append(BS + "subsection{Experience ratings: paired contrasts}\n")
out.append(table(
    "table", "H",
    "Paired Wilcoxon signed-rank contrasts with A0 for each experience rating (complete cases). $" + BS +
    "Delta M$ = ablation mean minus A0 mean. $p_{" + BS + "mathrm{Holm}}$ is adjusted within each rating.",
    "tab:wilcoxon", "@{}llrrrr@{}",
    "Rating & Contrast & $n$ & $" + BS + "Delta M$ & $p$ & $p_{" + BS + "mathrm{Holm}}$", rows))

r["gen"] = pd.to_numeric(r.generation_ms) / 1000
r["el"] = pd.to_numeric(r.elapsed_ms) / 1000
r["prelen"] = r.pre_display_text.fillna("").astype(str).str.len()
r["finlen"] = r.final_text.fillna("").astype(str).str.len()
rows = []
for c in CONDITIONS:
    d = r[r.condition_code == c]
    rows.append(f"{c} & {d.prelen.mean():.1f} & {d.finlen.mean():.1f} & "
                f"{pd.to_numeric(d.selected_suggestion_count).mean():.2f} & {d.gen.mean():.1f} & {d.el.median():.0f}")
out.append(BS + "subsection{Behavioural measures}\n")
out.append(table(
    "table", "H",
    "Behavioural measures per condition (15 trials each). Means unless stated; text lengths in characters, "
    "times in seconds.",
    "tab:behaviour", "@{}lrrrrr@{}",
    "Condition & Pre-text & Final text & Selected & Gen. (s) & Trial med. (s)", rows))

pv = detect_prompt_versions(ev)
r2 = r.merge(pv[["participant_code", "prompt_version"]], on="participant_code")
rows = []
for (v, c), d in r2.groupby(["prompt_version", "condition_code"]):
    vc = d.participation_category.value_counts()
    rows.append(f"{v} & {c} & {int(d.rationale_participation_derived.sum())}/{len(d)} & {vc.get('self_text_only', 0)} & "
                f"{vc.get('suggestions_only', 0)} & {vc.get('both', 0)} & {vc.get('none', 0)}")
out.append(BS + "subsection{Prompt version}\n")
out.append("Six participants received the original prompt (v1) and nine the revised prompt (v2); see Appendix~" + BS +
           "ref{app:prompts}. Table~" + BS + "ref{tab:prompt-split} is descriptive only, because the groups are "
           "small and prompt version follows recruitment order.\n")
out.append(table(
    "table", "H", "Participation and response patterns by prompt version and condition.", "tab:prompt-split",
    "@{}llrrrrr@{}", "Prompt & Cond. & Particip. & Text only & Sugg." + BS + " only & Both & Neither", rows))

open("report/appendix/appendix_d.tex", "w", encoding="utf-8").write("\n".join(out))
print("written appendix_d.tex;", pv.prompt_version.value_counts().to_dict())
