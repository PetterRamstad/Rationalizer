"""Descriptive and comparative analysis for the Rationalizer user-effects study.

Primary participation is derived from raw final-text and selection fields. GEE
and paired exact McNemar analyses are candidate approaches, not a model-selection
contest. Freeze exclusions and assumptions before confirmatory analysis.
"""

import json

import pandas as pd

CONDITIONS = ["A0", "A1", "A2", "A3", "A4"]
PLANNED_ABLATIONS = ["A1", "A2", "A3", "A4"]
RATING_MEASURES = ("agency", "authenticity", "helpfulness", "influence", "effort")


def _to_list(value):
    """Normalize JSON-loaded lists while treating null/blank values as no selection."""
    if isinstance(value, list):
        return value
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        try:
            decoded = json.loads(text)
            return decoded if isinstance(decoded, list) else []
        except json.JSONDecodeError:
            return [text]
    return []


def load_events(path="study_events.csv"):
    events = pd.read_csv(path)
    events["payload"] = events["payload_json"].apply(
        lambda value: json.loads(value) if isinstance(value, str) else {}
    )
    return events


def derive_participation(responses):
    """Derive the primary outcome and mutually exclusive patterns from raw fields.

    Final text only does not prove fully independent authorship: the participant
    may have edited wording after suggestions appeared. Pre-display self-input is
    measured separately from the editable final response.
    """
    data = responses.copy()
    final_text = data.get("final_text", pd.Series("", index=data.index))
    final_text = final_text.fillna("").astype(str).str.strip()
    selected = data.get(
        "selected_rationales",
        pd.Series([[] for _ in range(len(data))], index=data.index),
    ).apply(_to_list)
    selected_count = selected.apply(len)
    final_present = final_text.ne("")
    suggestions_present = selected_count.gt(0)

    data["final_text_present_derived"] = final_present
    data["selected_suggestion_count_derived"] = selected_count
    data["suggestions_selected_derived"] = suggestions_present
    data["rationale_participation_derived"] = final_present | suggestions_present
    data["participation_pattern_derived"] = "neither"
    data.loc[final_present & ~suggestions_present, "participation_pattern_derived"] = (
        "self_text_only"
    )
    data.loc[~final_present & suggestions_present, "participation_pattern_derived"] = (
        "suggestions_only"
    )
    data.loc[final_present & suggestions_present, "participation_pattern_derived"] = (
        "both"
    )
    data["rationale_participation"] = data["rationale_participation_derived"]

    pre_display = data.get("pre_display_text", pd.Series("", index=data.index))
    data["self_text_present_derived"] = (
        pre_display.fillna("").astype(str).str.strip().ne("")
    )
    if "rationale_participation" in responses:
        stored = responses["rationale_participation"].fillna(False).astype(bool)
        data["stored_primary_outcome_mismatch"] = stored.ne(
            data["rationale_participation_derived"]
        )
    else:
        data["stored_primary_outcome_mismatch"] = False
    return data


def response_table(events):
    """Flatten response events and derive outcomes from the source fields."""
    rows = events.loc[
        events["event_type"].isin(["response", "response_revision"])
    ].copy()
    if rows.empty:
        return rows
    # Preserve every original/revision event in the export, but analyse only the
    # latest participant-submitted response for each assigned condition/item.
    sort_columns = [
        column for column in ("event_id", "timestamp_utc") if column in rows.columns
    ]
    if sort_columns:
        rows = rows.sort_values(sort_columns)
    identity = [
        column
        for column in ("participant_code", "condition_code", "item_id")
        if column in rows.columns
    ]
    if len(identity) == 3:
        rows = rows.drop_duplicates(subset=identity, keep="last")
    payloads = pd.json_normalize(
        rows["payload"].apply(lambda value: value if isinstance(value, dict) else {})
    )
    payloads.index = rows.index
    base_columns = [
        column
        for column in (
            "event_id",
            "timestamp_utc",
            "participant_code",
            "condition_code",
            "item_id",
            "event_type",
        )
        if column in rows.columns
    ]
    # Event-level identity and assignment fields are canonical; the payload can
    # repeat these values. Keep only one copy of each column for CSV ingestion.
    payloads = payloads.drop(
        columns=[column for column in base_columns if column in payloads.columns]
    )
    data = pd.concat([rows[base_columns], payloads], axis=1)
    # Keep a copy of the app's stored flag so a mismatch can be audited.
    stored = (
        data["rationale_participation"].copy()
        if "rationale_participation" in data
        else None
    )
    result = derive_participation(data)
    if stored is not None:
        result["stored_primary_outcome_mismatch"] = (
            stored.fillna(False)
            .astype(bool)
            .ne(result["rationale_participation_derived"])
        )
    return result


def validate_sessions(responses):
    """Return visible data-quality issues; never silently discard bad sessions."""
    issues = []
    if responses.empty:
        return ["No response rows found."]
    if "participant_code" not in responses or "condition_code" not in responses:
        return ["Missing participant_code or condition_code."]
    for participant, group in responses.groupby("participant_code", dropna=False):
        codes = group["condition_code"].tolist()
        if len(group) != 5:
            issues.append(
                f"{participant}: expected 5 response rows, found {len(group)}"
            )
        if set(codes) != set(CONDITIONS) or len(set(codes)) != 5:
            issues.append(
                f"{participant}: does not have exactly one response per condition"
            )
        if group["condition_code"].duplicated().any():
            issues.append(f"{participant}: duplicate response for a condition")
        if "trial_position" in group:
            positions = sorted(
                pd.to_numeric(group["trial_position"], errors="coerce")
                .dropna()
                .tolist()
            )
            if positions != [0, 1, 2, 3, 4]:
                issues.append(
                    f"{participant}: trial positions are missing or duplicated"
                )
        if "item_id" in group and group["item_id"].nunique() != len(group):
            issues.append(f"{participant}: repeated or missing item ID within session")
        if (
            "stored_primary_outcome_mismatch" in group
            and group["stored_primary_outcome_mismatch"].any()
        ):
            issues.append(
                f"{participant}: stored participation flag disagrees with the derived outcome"
            )
    return issues


def condition_descriptives(responses):
    """Summarize observed outcomes without claiming inferential evidence."""
    if responses.empty:
        return pd.DataFrame()
    working = derive_participation(responses)
    numeric = [
        "trial_position",
        "rating",
        "time_to_first_character_ms",
        "reflection_wait_ms",
        "generation_ms",
        "elapsed_ms",
        "task_duration_ms",
        "selected_suggestion_count",
        "not_selected_suggestion_count",
    ]
    numeric += [f"outcome_ratings.{name}" for name in RATING_MEASURES]
    for column in numeric:
        if column in working:
            working[column] = pd.to_numeric(working[column], errors="coerce")

    working["pre_display_text"] = (
        working.get("pre_display_text", pd.Series("", index=working.index))
        .fillna("")
        .astype(str)
    )
    working["final_text"] = (
        working.get("final_text", pd.Series("", index=working.index))
        .fillna("")
        .astype(str)
    )
    working["pre_display_characters"] = working["pre_display_text"].str.len()
    working["final_characters"] = working["final_text"].str.len()

    aggregations = {
        "n_trials": ("item_id", "count"),
        "participation_rate": ("rationale_participation_derived", "mean"),
        "self_input_before_suggestions_rate": ("self_text_present_derived", "mean"),
        "final_text_rate": ("final_text_present_derived", "mean"),
        "suggestion_selected_rate": ("suggestions_selected_derived", "mean"),
        "both_rate": (
            "participation_pattern_derived",
            lambda values: values.eq("both").mean(),
        ),
        "self_text_only_rate": (
            "participation_pattern_derived",
            lambda values: values.eq("self_text_only").mean(),
        ),
        "suggestions_only_rate": (
            "participation_pattern_derived",
            lambda values: values.eq("suggestions_only").mean(),
        ),
        "neither_rate": (
            "participation_pattern_derived",
            lambda values: values.eq("neither").mean(),
        ),
        "mean_pre_display_characters": ("pre_display_characters", "mean"),
        "mean_final_characters": ("final_characters", "mean"),
        "mean_selected_suggestions": ("selected_suggestion_count_derived", "mean"),
    }
    for column in (
        "generation_ms",
        "elapsed_ms",
        "task_duration_ms",
        "reflection_wait_ms",
    ):
        if column in working:
            aggregations["mean_" + column] = (column, "mean")
    for measure in RATING_MEASURES:
        column = "outcome_ratings." + measure
        if column in working:
            working[column] = pd.to_numeric(working[column], errors="coerce")
            aggregations["mean_" + measure] = (column, "mean")
    return (
        working.groupby("condition_code", dropna=False)
        .agg(**aggregations)
        .reindex(CONDITIONS)
        .reset_index(names="condition_code")
    )


def _complete_sessions(responses):
    working = derive_participation(responses)
    complete_codes = []
    for participant, group in working.groupby("participant_code"):
        if (
            len(group) == 5
            and set(group["condition_code"]) == set(CONDITIONS)
            and group["condition_code"].nunique() == 5
        ):
            complete_codes.append(participant)
    return working[
        working["participant_code"].isin(complete_codes)
    ].copy(), complete_codes


def paired_mcnemar_comparisons(responses, bootstrap_reps=2000, seed=42):
    """Paired binary contrasts, exact McNemar tests, participant bootstrap risk CIs.

    This is a sensitivity analysis. All four A0 comparisons use the same complete
    five-trial participant set. The completeness rule must be preregistered.
    """
    import numpy as np
    from scipy.stats import binomtest
    from statsmodels.stats.multitest import multipletests

    working, complete_codes = _complete_sessions(responses)
    if len(complete_codes) < 2:
        raise ValueError("Too few complete sessions for paired comparisons.")
    pivot = working.pivot(
        index="participant_code",
        columns="condition_code",
        values="rationale_participation_derived",
    ).reindex(columns=CONDITIONS)
    if pivot[CONDITIONS].isna().any().any():
        raise ValueError(
            "Complete-session outcome matrix unexpectedly contains missing values."
        )

    rng = np.random.default_rng(seed)
    rows, raw_ps = [], []
    for condition in PLANNED_ABLATIONS:
        a0 = pivot["A0"].astype(int).to_numpy()
        ablation = pivot[condition].astype(int).to_numpy()
        gain = int(((a0 == 0) & (ablation == 1)).sum())
        loss = int(((a0 == 1) & (ablation == 0)).sum())
        discordant = gain + loss
        p_value = (
            float(binomtest(gain, discordant, p=0.5).pvalue) if discordant else 1.0
        )
        differences = ablation - a0
        if bootstrap_reps > 0:
            indices = rng.integers(
                0, len(differences), size=(bootstrap_reps, len(differences))
            )
            bootstrap_means = differences[indices].mean(axis=1)
            ci_low, ci_high = np.quantile(bootstrap_means, [0.025, 0.975]).tolist()
        else:
            ci_low, ci_high = float("nan"), float("nan")
        raw_ps.append(p_value)
        rows.append(
            {
                "contrast": f"A0 vs {condition}",
                "ablation_condition": condition,
                "n_complete_participants": len(a0),
                "a0_participation_rate": float(a0.mean()),
                "ablation_participation_rate": float(ablation.mean()),
                "risk_difference_ablation_minus_a0": float(differences.mean()),
                "risk_difference_bootstrap_ci_low": float(ci_low),
                "risk_difference_bootstrap_ci_high": float(ci_high),
                "a0_only_discordant": loss,
                "ablation_only_discordant": gain,
                "discordant_pairs": discordant,
                "p_exact_mcnemar": p_value,
            }
        )
    adjusted = multipletests(raw_ps, alpha=0.05, method="holm")[1]
    for row, adjusted_p in zip(rows, adjusted):
        row["p_holm_adjusted"] = float(adjusted_p)
    return pd.DataFrame(rows), len(complete_codes)


def fit_primary_gee(responses):
    """Fit a candidate marginal logistic GEE; inspect convergence and sparse cells."""
    import numpy as np
    from statsmodels.api import cov_struct, families
    from statsmodels.formula.api import gee
    from statsmodels.stats.multitest import multipletests

    working, complete_codes = _complete_sessions(responses)
    if len(complete_codes) < 2:
        raise ValueError(
            "Too few complete sessions for candidate repeated-measures GEE."
        )
    required = {"participant_code", "condition_code", "item_id", "trial_position"}
    missing = required - set(working.columns)
    if missing:
        raise ValueError(
            "Missing required analysis fields: " + ", ".join(sorted(missing))
        )

    working["rationale_participation_derived"] = working[
        "rationale_participation_derived"
    ].astype(int)
    working["trial_position"] = pd.to_numeric(working["trial_position"], errors="raise")
    working["condition_code"] = pd.Categorical(
        working["condition_code"], categories=CONDITIONS
    )
    formula = (
        'rationale_participation_derived ~ C(condition_code, Treatment(reference="A0"))'
        " + C(item_id) + C(trial_position)"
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
        name
        for name in fitted.params.index
        if name.startswith("C(condition_code") and "[T." in name
    ]
    p_values = [float(fitted.pvalues[name]) for name in names]
    adjusted = (
        multipletests(p_values, alpha=0.05, method="holm")[1]
        if p_values
        else np.array([])
    )
    rows = []
    for index, name in enumerate(names):
        estimate = float(fitted.params[name])
        ci_low, ci_high = fitted.conf_int().loc[name].tolist()
        condition = name.rsplit("[T.", 1)[-1].rstrip("]")
        rows.append(
            {
                "contrast": f"A0 vs {condition}",
                "ablation_condition": condition,
                "n_complete_participants": len(complete_codes),
                "log_odds_difference_ablation_minus_a0": estimate,
                "odds_ratio_ablation_vs_a0": float(np.exp(estimate)),
                "odds_ratio_ci_low": float(np.exp(ci_low)),
                "odds_ratio_ci_high": float(np.exp(ci_high)),
                "p_unadjusted": float(fitted.pvalues[name]),
                "p_holm_adjusted": float(adjusted[index]),
            }
        )
    return fitted, pd.DataFrame(rows), len(complete_codes)


GEE_MAX_ABS_LOG_ODDS = 10.0


def gee_is_usable(gee_results):
    """Return (usable, reason). Separation shows up as missing or huge log-odds."""
    import numpy as np

    if gee_results is None or gee_results.empty:
        return False, "no estimable condition contrasts"
    estimates = gee_results["log_odds_difference_ablation_minus_a0"].to_numpy(dtype=float)
    if not np.all(np.isfinite(estimates)):
        return False, "non-finite estimates (outcome separation)"
    if np.any(np.abs(estimates) > GEE_MAX_ABS_LOG_ODDS):
        return False, (
            f"implausible estimates (|log-odds| > {GEE_MAX_ABS_LOG_ODDS:g}), "
            "which indicates outcome separation"
        )
    return True, ""


def _firth_fit(X, y, max_iter=100, tol=1e-8, fixed_zero=None):
    """Firth (1993) bias-reduced logistic regression by modified Newton steps.

    Returns coefficients and the penalised log-likelihood
    l(b) + 0.5 * log|X'WX|, which stays finite under separation.
    ``fixed_zero`` holds one coefficient at 0 while keeping the full model's
    penalty, as in the penalised likelihood-ratio test of Heinze & Schemper (2002).
    """
    import numpy as np

    beta = np.zeros(X.shape[1])

    def penalised_loglik(b):
        p = 1 / (1 + np.exp(-(X @ b)))
        p = np.clip(p, 1e-12, 1 - 1e-12)
        info = X.T @ (X * (p * (1 - p))[:, None])
        sign, logdet = np.linalg.slogdet(info)
        return float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)) + 0.5 * logdet)

    current = penalised_loglik(beta)
    for _ in range(max_iter):
        p = 1 / (1 + np.exp(-(X @ beta)))
        w = p * (1 - p)
        info = X.T @ (X * w[:, None])
        info_inv = np.linalg.pinv(info)
        hat = np.einsum("ij,jk,ik->i", X * np.sqrt(w)[:, None], info_inv, X * np.sqrt(w)[:, None])
        score = X.T @ (y - p + hat * (0.5 - p))
        if fixed_zero is None:
            step = info_inv @ score
        else:
            free = np.delete(np.arange(X.shape[1]), fixed_zero)
            step = np.zeros(X.shape[1])
            step[free] = np.linalg.pinv(info[np.ix_(free, free)]) @ score[free]
        # Step halving keeps the penalised likelihood increasing.
        for _ in range(30):
            candidate = beta + step
            value = penalised_loglik(candidate)
            if value >= current - 1e-12:
                break
            step = step / 2
        beta, previous, current = candidate, current, value
        if np.max(np.abs(step)) < tol or abs(current - previous) < tol:
            break
    return beta, current


def fit_firth_logistic(responses, bootstrap_reps=2000, seed=42):
    """Firth-penalised logistic model, used when the planned GEE hits separation.

    Same fixed terms as the planned GEE (condition vs A0, item, trial position).
    Point estimates are Firth estimates. Intervals are participant-level
    percentile bootstrap 95% CIs, which respect the repeated-measures design.
    p-values come from penalised likelihood-ratio tests (dropping one
    condition column at a time); these treat trials as independent, so the
    bootstrap interval is the primary uncertainty measure. Holm adjustment is
    applied across the four planned contrasts.
    """
    import numpy as np
    from patsy import dmatrices
    from scipy.stats import chi2
    from statsmodels.stats.multitest import multipletests

    working, complete_codes = _complete_sessions(responses)
    if len(complete_codes) < 2:
        raise ValueError("Too few complete sessions for the Firth model.")
    working["y"] = working["rationale_participation_derived"].astype(int)
    working["trial_position"] = pd.to_numeric(working["trial_position"], errors="raise")
    working["condition_code"] = pd.Categorical(working["condition_code"], categories=CONDITIONS)
    formula = (
        'y ~ C(condition_code, Treatment(reference="A0")) + C(item_id) + C(trial_position)'
    )
    y_frame, X_frame = dmatrices(formula, working, return_type="dataframe")
    names = [n for n in X_frame.columns if n.startswith("C(condition_code") and "[T." in n]
    index = [X_frame.columns.get_loc(n) for n in names]
    X = X_frame.to_numpy(dtype=float)
    y = y_frame.to_numpy(dtype=float).ravel()

    beta, full_loglik = _firth_fit(X, y)
    p_values = []
    for column in index:
        _, reduced_loglik = _firth_fit(X, y, fixed_zero=column)
        statistic = max(0.0, 2 * (full_loglik - reduced_loglik))
        p_values.append(float(chi2.sf(statistic, df=1)))
    adjusted = multipletests(p_values, alpha=0.05, method="holm")[1]

    rng = np.random.default_rng(seed)
    codes = np.array(complete_codes)
    rows_by_code = {code: np.flatnonzero(working["participant_code"].to_numpy() == code) for code in codes}
    draws = []
    for _ in range(bootstrap_reps):
        sample = rng.choice(codes, size=len(codes), replace=True)
        rows = np.concatenate([rows_by_code[c] for c in sample])
        b, _ = _firth_fit(X[rows], y[rows])
        draws.append(b[index])
    draws = np.array(draws)

    results = []
    for k, (name, column) in enumerate(zip(names, index)):
        condition = name.rsplit("[T.", 1)[-1].rstrip("]")
        low, high = np.percentile(draws[:, k], [2.5, 97.5])
        results.append(
            {
                "contrast": f"A0 vs {condition}",
                "ablation_condition": condition,
                "n_complete_participants": len(complete_codes),
                "log_odds_difference_ablation_minus_a0": float(beta[column]),
                "odds_ratio_ablation_vs_a0": float(np.exp(beta[column])),
                "odds_ratio_bootstrap_ci_low": float(np.exp(low)),
                "odds_ratio_bootstrap_ci_high": float(np.exp(high)),
                "p_penalised_lrt": p_values[k],
                "p_holm_adjusted": float(adjusted[k]),
            }
        )
    return pd.DataFrame(results), len(complete_codes)


# --- Prompt-version detection --------------------------------------------------
# The rationale prompt changed mid-collection (commit a692c6a,
# "evidence-grounding-v2") but every generation event carries the same
# prompt_template_version label. Both versions' grounding text is frozen here so
# the logged prompt_sha256 can be matched without reading old code from git.
PROMPT_V1_GROUNDING = (
    "Use only facts supplied below. Do not invent actions, interface details, preferences, "
    "feelings, motives, outcomes, or causes. Do not claim to know the participant's reason "
    "unless they supplied it."
)
PROMPT_V2_GROUNDING = (
    "Use only facts supplied below. Do not invent actions, interface details, preferences, "
    "feelings, motives, outcomes, or causes. Do not claim to know the participant's reason "
    "unless they supplied it. Treat interface options and displayed information as features "
    "of the page, not proof that the participant read, understood, used, or benefited from them. "
    "A recorded click or opening event supports only that recorded interaction; it does not "
    "prove a successful update, submission, transaction, or downstream outcome. Use task "
    "context and behavior details only when they are actually present in this condition's prompt."
)
PROMPT_VERSIONS = ("v1", "v2")


def build_prompt_version(req, condition, version):
    """Rebuild the generation prompt as version 'v1' (original) or 'v2' (current).

    v2 is the current rationalizer_app build_prompt. v1 is identical except for
    one grounding sentence, so it is rebuilt by swapping that frozen sentence.
    Raises if the current generator no longer contains the frozen v2 text, so a
    later prompt change cannot silently pass as v2.
    """
    from rationalizer_app.generator import build_prompt

    prompt = build_prompt(req, condition)
    if prompt.count(PROMPT_V2_GROUNDING) != 1:
        raise ValueError(
            "rationalizer_app.generator.build_prompt no longer contains the frozen "
            "v2 grounding sentence; update PROMPT_V2_GROUNDING before detecting versions"
        )
    if version == "v2":
        return prompt
    if version == "v1":
        return prompt.replace(PROMPT_V2_GROUNDING, PROMPT_V1_GROUNDING)
    raise ValueError(f"Unknown prompt version: {version}")


def _prompt_request_from_payload(participant_code, condition_code, item_id, payload):
    """Recreate the GenerateRequest fields that the logged payload preserves.

    Task context, chosen/rejected rationales and custom scale labels are not
    logged, so only context-free prompts with default scale labels can be rebuilt.
    """
    from rationalizer_app.schemas import GenerateRequest

    behavior = payload.get("behavior_notes_text_to_model")
    return GenerateRequest(
        participant_code=str(participant_code),
        condition=str(condition_code),
        item_id=str(item_id),
        item_text=str(payload.get("item_text") or ""),
        rating=int(payload["rating"]),
        behavior_notes=behavior if isinstance(behavior, str) else "",
        self_input=str(payload.get("self_input_to_model") or ""),
    )


def detect_prompt_versions(events):
    """Identify which prompt version each participant's generations used.

    For every generation event whose prompt did not include task context, the
    prompt is rebuilt with each frozen version and its sha256 compared with the
    logged prompt_sha256. Returns one row per participant with generation
    events: prompt_version is the single matching version, 'mixed' if different
    trials match different versions, or 'unknown' if no trial matches.
    matched_trials counts checked generation events that matched any version;
    checked_trials counts events that could be rebuilt and compared.
    """
    import hashlib

    from rationalizer_app.conditions import get_condition

    columns = ["participant_code", "prompt_version", "matched_trials", "checked_trials"]
    if "event_type" not in events:
        raise KeyError("events table has no event_type column")
    generations = events.loc[events["event_type"].eq("generation")]
    if generations.empty:
        raise ValueError("no generation events to check")
    if "payload" in generations:
        payloads = generations["payload"]
    else:
        payloads = generations["payload_json"].apply(
            lambda value: json.loads(value) if isinstance(value, str) else {}
        )
    stats = {}
    for (_, row), payload in zip(generations.iterrows(), payloads):
        code = row["participant_code"]
        entry = stats.setdefault(code, {"versions": set(), "matched": 0, "checked": 0})
        if not isinstance(payload, dict) or payload.get("context_supplied_to_prompt"):
            continue
        logged = payload.get("prompt_sha256")
        if not logged:
            continue
        try:
            condition = get_condition(row["condition_code"])
            req = _prompt_request_from_payload(
                code, row["condition_code"], row["item_id"], payload
            )
        except (KeyError, TypeError, ValueError):
            continue
        entry["checked"] += 1
        matched = [
            version
            for version in PROMPT_VERSIONS
            if hashlib.sha256(
                build_prompt_version(req, condition, version).encode("utf-8")
            ).hexdigest()
            == logged
        ]
        if matched:
            entry["matched"] += 1
            entry["versions"].update(matched)
    rows = []
    for code, entry in stats.items():
        versions = entry["versions"]
        label = (
            "unknown"
            if not versions
            else (next(iter(versions)) if len(versions) == 1 else "mixed")
        )
        rows.append([code, label, entry["matched"], entry["checked"]])
    return (
        pd.DataFrame(rows, columns=columns)
        .sort_values("participant_code")
        .reset_index(drop=True)
    )


def compare_primary_analyses(responses):
    """Run candidate GEE and paired McNemar approaches for comparison."""
    _, gee_results, gee_n = fit_primary_gee(responses)
    paired_results, paired_n = paired_mcnemar_comparisons(responses)
    return {
        "gee": gee_results,
        "paired_mcnemar": paired_results,
        "n_complete_gee": gee_n,
        "n_complete_paired": paired_n,
    }


if __name__ == "__main__":
    events = load_events()
    responses = response_table(events)
    print("Response rows:", len(responses))
    print("Validation issues:")
    for issue in validate_sessions(responses):
        print(" -", issue)
    print("\nCondition descriptives:")
    print(condition_descriptives(responses).to_string(index=False))
    print(
        "\nPrimary outcome: derived as non-empty final_text OR >=1 selected rationales."
    )
    print(
        "Inspect missingness, item mapping, trial order, sparse outcomes and model stability."
    )
    try:
        results = compare_primary_analyses(responses)
        print(
            f"\nCandidate logistic GEE (complete sessions n={results['n_complete_gee']}):"
        )
        print(results["gee"].to_string(index=False))
        print(
            f"\nPaired exact McNemar alternative (complete sessions n={results['n_complete_paired']}):"
        )
        print(results["paired_mcnemar"].to_string(index=False))
    except (ValueError, KeyError, ImportError) as error:
        print("\nInferential analyses not both fitted:", error)
