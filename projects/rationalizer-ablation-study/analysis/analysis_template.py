"""Descriptive analysis starter for user effects, not AI-output quality ranking."""
import json

import pandas as pd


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
    return pd.concat([base, payloads], axis=1)


def condition_descriptives(responses):
    """Descriptive summaries only; inferential models must be preregistered."""
    if responses.empty:
        return pd.DataFrame()
    working = responses.copy()
    numeric = [
        "rating", "time_to_first_character_ms", "reflection_wait_ms",
        "generation_ms", "elapsed_ms", "selected_suggestion_count",
        "not_selected_suggestion_count", "outcome_ratings.agency",
        "outcome_ratings.authenticity", "outcome_ratings.helpfulness",
        "outcome_ratings.influence", "outcome_ratings.effort",
    ]
    for column in numeric:
        if column in working:
            working[column] = pd.to_numeric(working[column], errors="coerce")
    if "rationale_participation" not in working:
        working["rationale_participation"] = (
            working.get("final_text", pd.Series("", index=working.index)).fillna("").str.strip().ne("")
            | working.get("selected_rationales", pd.Series([[]] * len(working), index=working.index)).apply(
                lambda values: bool(values) if isinstance(values, list) else False
            )
        )
    aggregations = {
        "n_items": ("item_id", "count"),
        "rationale_participation_rate": ("rationale_participation", "mean"),
        "mean_pre_display_characters": ("pre_display_text", lambda x: x.fillna("").str.len().mean()),
        "mean_final_characters": ("final_text", lambda x: x.fillna("").str.len().mean()),
        "mean_generation_ms": ("generation_ms", "mean"),
        "mean_elapsed_ms": ("elapsed_ms", "mean"),
    }
    if "final_text_present" in working:
        aggregations["final_text_present_rate"] = ("final_text_present", "mean")
    else:
        aggregations["final_text_present_rate"] = ("final_text", lambda x: x.fillna("").str.strip().ne("").mean())
    for measure in ["agency", "authenticity", "helpfulness", "influence", "effort"]:
        column = "outcome_ratings." + measure
        if column in working:
            aggregations["mean_" + measure] = (column, "mean")
    return working.groupby("condition_code", dropna=False).agg(**aggregations).reset_index()


if __name__ == "__main__":
    events = load_events()
    responses = response_table(events)
    print(condition_descriptives(responses).to_string(index=False))
    print("Use preregistered repeated-measures models for confirmatory comparisons; summaries above are descriptive.")
