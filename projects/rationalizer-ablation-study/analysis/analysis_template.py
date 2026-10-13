"""Descriptive and confirmatory analysis starter for user effects.

The primary outcome is final rationale participation, not generated-candidate quality.
Finalize the missing-data rule and model with the supervisor before preregistration.
"""
import json
from pathlib import Path

import pandas as pd


CONDITIONS = ["A0", "A1", "A2", "A3", "A4"]
PLANNED_ABLATIONS = ["A1", "A2", "A3", "A4"]


def load_events(path="study_events.csv"):
    events = pd.read_csv(path)
    events["payload"] = events["payload_json"].apply(json.loads)
    return events


def response_table(events):
    rows = events.loc[events["event_type"] == "response"].copy()
    if rows.empty:
        return rows
    payloads = pd.json_normalize(rows["payload"])
    payloads.index = rows.index
    base = rows[["event_id", "timestamp_utc", "participant_code", "condition_code", "item_id"]]
    data = pd.concat([base, payloads], axis=1)
    if "rationale_participation" not in data:
        final_text = data.get("final_text", pd.Series("", index=data.index)).fillna("").astype(str).str.strip()
        selected = data.get(
            "selected_rationales", pd.Series([[] for _ in range(len(data))], index=data.index)
        ).apply(lambda values: bool(values) if isinstance(values, list) else False)
        data["rationale_participation"] = final_text.ne("") | selected
    data["rationale_participation"] = data["rationale_participation"].astype(bool)
    return data


def validate_sessions(responses):
    """Return issues; do not silently drop bad/incomplete sessions."""
    issues = []
    for participant, group in responses.groupby("participant_code"):
        codes = group["condition_code"].tolist()
        if len(group) != 5:
            issues.append(f"{participant}: expected 5 response rows, found {len(group)}")
        if set(codes) != set(CONDITIONS) or len(set(codes)) != 5:
            issues.append(f"{participant}: does not have exactly one response per condition")
        if "trial_position" in group and sorted(pd.to_numeric(group["trial_position"], errors="coerce").dropna().tolist()) != [0, 1, 2, 3, 4]:
            issues.append(f"{participant}: trial positions are missing or duplicated")
        if group["item_id"].nunique() != len(group):
            issues.append(f"{participant}: repeated item ID within session")
    return issues


def condition_descriptives(responses):
    """Summarize observed participant outcomes by condition."""
    if responses.empty:
        return pd.DataFrame()
    working = responses.copy()
    numeric = [
        "trial_position", "rating", "time_to_first_character_ms", "reflection_wait_ms",
        "generation_ms", "elapsed_ms", "task_duration_ms", "selected_suggestion_count",
        "not_selected_suggestion_count",
    ]
    numeric += [f"outcome_ratings.{name}" for name in
                ("agency", "authenticity", "helpfulness", "influence", "effort")]
    for column in numeric:
        if column in working:
            working[column] = pd.to_numeric(working[column], errors="coerce")

    working["pre_display_text"] = working.get("pre_display_text", pd.Series("", index=working.index)).fillna("").astype(str)
    working["final_text"] = working.get("final_text", pd.Series("", index=working.index)).fillna("").astype(str)
    working["self_text_present"] = working["pre_display_text"].str.strip().ne("")
    working["final_text_present_derived"] = working["final_text"].str.strip().ne("")
    if "selected_rationales" in working:
        working["selected_suggestion_count_derived"] = working["selected_rationales"].apply(
            lambda values: len(values) if isinstance(values, list) else 0
        )
    else:
        working["selected_suggestion_count_derived"] = 0

    aggregations = {
        "n_trials": ("item_id", "count"),
        "participation_rate": ("rationale_participation", "mean"),
        "self_input_before_suggestions_rate": ("self_text_present", "mean"),
        "final_text_rate": ("final_text_present_derived", "mean"),
        "mean_pre_display_characters": ("pre_display_text", lambda values: values.str.len().mean()),
        "mean_final_characters": ("final_text", lambda values: values.str.len().mean()),
        "mean_selected_suggestions": ("selected_suggestion_count_derived", "mean"),
    }
    for column in ("generation_ms", "elapsed_ms", "task_duration_ms", "reflection_wait_ms"):
        if column in working:
            aggregations["mean_" + column] = (column, "mean")
    for measure in ("agency", "authenticity", "helpfulness", "influence", "effort"):
        column = "outcome_ratings." + measure
        if column in working:
            working[column] = pd.to_numeric(working[column], errors="coerce")
            aggregations["mean_" + measure] = (column, "mean")
    return working.groupby("condition_code", dropna=False).agg(**aggregations).reindex(CONDITIONS).reset_index(names="condition_code")


def fit_primary_gee(responses):
    """Fit a provisional clustered logistic GEE for the binary primary outcome.

    Require one complete five-trial session per included participant for this
    initial template. The final missing-data/exclusion rule must be preregistered.
    """
    from statsmodels.api import cov_struct, families
    from statsmodels.formula.api import gee
    from statsmodels.stats.multitest import multipletests
    import numpy as np

    if responses.empty:
        raise ValueError("No response data to analyze.")
    working = responses.copy()
    complete_codes = [
        participant for participant, group in working.groupby("participant_code")
        if len(group) == 5 and set(group["condition_code"]) == set(CONDITIONS)
        and group["condition_code"].nunique() == 5
    ]
    working = working[working["participant_code"].isin(complete_codes)].copy()
    if working["participant_code"].nunique() < 2:
        raise ValueError("Too few complete sessions for the provisional repeated-measures model.")
    required = {"participant_code", "condition_code", "item_id", "trial_position", "rationale_participation"}
    missing = required - set(working.columns)
    if missing:
        raise ValueError("Missing required analysis fields: " + ", ".join(sorted(missing)))

    working["rationale_participation"] = working["rationale_participation"].astype(int)
    working["trial_position"] = pd.to_numeric(working["trial_position"], errors="raise")
    formula = (
        'rationale_participation ~ C(condition_code, Treatment(reference="A0"))'
        ' + C(item_id) + C(trial_position)'
    )
    model = gee(
        formula,
        groups="participant_code",
        data=working,
        family=families.Binomial(),
        cov_struct=cov_struct.Exchangeable(),
    )
    fitted = model.fit()
    names = [
        name for name in fitted.params.index
        if name.startswith("C(condition_code") and "[T." in name
    ]
    p_values = [float(fitted.pvalues[name]) for name in names]
    adjusted = multipletests(p_values, method="holm")[1] if p_values else np.array([])
    rows = []
    for index, name in enumerate(names):
        estimate = float(fitted.params[name])
        ci_low, ci_high = fitted.conf_int().loc[name].tolist()
        condition = name.rsplit("[T.", 1)[-1].rstrip("]")
        rows.append({
            "contrast": f"A0 vs {condition}",
            "ablation_condition": condition,
            "log_odds_difference_vs_A0": estimate,
            "odds_ratio_vs_A0": float(np.exp(estimate)),
            "odds_ratio_ci_low": float(np.exp(ci_low)),
            "odds_ratio_ci_high": float(np.exp(ci_high)),
            "p_unadjusted": float(fitted.pvalues[name]),
            "p_holm_adjusted": float(adjusted[index]),
        })
    return fitted, pd.DataFrame(rows), len(complete_codes)


if __name__ == "__main__":
    events = load_events()
    responses = response_table(events)
    print("Response rows:", len(responses))
    print("Validation issues:")
    for issue in validate_sessions(responses):
        print(" -", issue)
    print("\nDescriptive participant outcomes:")
    print(condition_descriptives(responses).to_string(index=False))
    print(
        "\nThe GEE output is provisional. Confirm the primary outcome, completeness rule, "
        "model assumptions and power with the supervisor before confirmatory interpretation."
    )
    try:
        _, contrasts, complete_n = fit_primary_gee(responses)
        print(f"\nProvisional GEE contrasts (complete sessions n={complete_n}):")
        print(contrasts.to_string(index=False))
    except ValueError as error:
        print("\nInferential model not fitted:", error)
