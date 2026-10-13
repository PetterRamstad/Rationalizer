"""Exploratory analysis starter; finalize models before main data collection."""
import json

import pandas as pd


def load_events(path="study_events.csv"):
    events = pd.read_csv(path)
    events["payload"] = events["payload_json"].apply(json.loads)
    return events


def flatten_responses(events):
    rows = events[events.event_type == "response"].copy()
    if rows.empty:
        return rows
    payloads = pd.json_normalize(rows.payload)
    payloads.index = rows.index
    columns = ["event_id", "timestamp_utc", "participant_code", "condition_code", "item_id"]
    return pd.concat([rows[columns], payloads], axis=1)


if __name__ == "__main__":
    events = load_events()
    print(events.event_type.value_counts(dropna=False))
    responses = flatten_responses(events)
    print(responses.groupby("condition_code").size())
    print("Pre-register outcomes and repeated-measures models before inferential analysis.")
