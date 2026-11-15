"""Conservative automatic checks for synthetic rationale benchmark outputs.

These checks identify surface-level issues and case-specific unsupported-claim
patterns. They do not establish semantic grounding or replace human review.
"""

import json
import re
from pathlib import Path

SPEC_PATH = Path(__file__).with_name("benchmark_evidence_specs.json")
with SPEC_PATH.open(encoding="utf-8") as _handle:
    EVIDENCE_SPEC = json.load(_handle)

CASE_SPECS = {
    entry["scenario_id"]: entry for entry in EVIDENCE_SPEC.get("cases", [])
}

FIRST_PERSON_RE = re.compile(
    r"\b(?:i|i'm|i've|i'd|i'll|me|my|mine|myself|we|our|ours|ourselves)\b",
    re.IGNORECASE,
)
TOKEN_RE = re.compile(r"[a-z0-9']+", re.IGNORECASE)
STOPWORDS = {
    "a", "about", "after", "again", "all", "also", "an", "and", "any", "as",
    "at", "be", "because", "been", "before", "being", "but", "by", "can",
    "could", "did", "do", "does", "doing", "done", "for", "from", "had",
    "has", "have", "having", "he", "her", "here", "hers", "him", "his",
    "how", "i", "if", "in", "into", "is", "it", "its", "me", "my", "of",
    "on", "or", "our", "ours", "ourselves", "she", "so", "some", "such",
    "than", "that", "the", "their", "theirs", "them", "then", "there",
    "these", "they", "this", "those", "through", "to", "too", "up", "us",
    "very", "was", "we", "were", "what", "when", "where", "which", "while",
    "who", "will", "with", "would", "you", "your", "yours",
}


def _content_tokens(text):
    return {
        token
        for token in TOKEN_RE.findall((text or "").casefold())
        if token not in STOPWORDS and len(token) > 2
    }


def _visible_evidence(case, condition):
    """Return only information that the current condition makes available."""
    sources = {
        "item": case.get("item_text", ""),
        "rating": str(case.get("rating", "")),
        "self_input": case.get("self_input", ""),
        "task_context": (
            case.get("task_context", "") if condition.rich_context else ""
        ),
        "behavior_notes": (
            case.get("behavior_notes", "") if condition.behavior_notes else ""
        ),
    }
    return {key: value for key, value in sources.items() if str(value).strip()}


def _pairwise_jaccard(candidates):
    token_sets = [_content_tokens(value) for value in candidates]
    values = []
    for left in range(len(token_sets)):
        for right in range(left + 1, len(token_sets)):
            union = token_sets[left] | token_sets[right]
            score = (
                len(token_sets[left] & token_sets[right]) / len(union)
                if union
                else 1.0
            )
            values.append(
                {
                    "candidate_left": left + 1,
                    "candidate_right": right + 1,
                    "content_token_jaccard": round(score, 4),
                }
            )
    return values


def evaluate_candidates(model, condition_code, case, condition, candidates):
    """Create one transparent diagnostic row per candidate.

    Lexical overlap and phrase-watch matches are diagnostic signals only.
    They must not be interpreted as semantic entailment or a final grounding
    decision.
    """
    scenario_id = case.get("scenario_id", "")
    case_spec = CASE_SPECS.get(scenario_id, {})
    evidence = _visible_evidence(case, condition)
    evidence_tokens = set().union(
        *(_content_tokens(value) for value in evidence.values())
    ) if evidence else set()
    pairwise = _pairwise_jaccard(candidates)

    rows = []
    for index, candidate in enumerate(candidates, start=1):
        candidate_tokens = _content_tokens(candidate)
        matched_tokens = candidate_tokens & evidence_tokens
        overlap = (
            len(matched_tokens) / len(candidate_tokens)
            if candidate_tokens
            else 0.0
        )
        watch_hits = []
        for rule in case_spec.get("watch_for", []):
            try:
                matched = re.search(
                    rule["pattern"], candidate, flags=re.IGNORECASE
                ) is not None
            except re.error as error:
                watch_hits.append(
                    {
                        "id": rule.get("id", "invalid_rule"),
                        "reason": f"Invalid watch pattern: {error}",
                    }
                )
                continue
            if matched:
                watch_hits.append(
                    {
                        "id": rule.get("id", "unnamed_rule"),
                        "reason": rule.get("reason", ""),
                    }
                )

        related_pairs = [
            pair for pair in pairwise
            if index in (pair["candidate_left"], pair["candidate_right"])
        ]
        rows.append(
            {
                "model_requested": model,
                "condition_code": condition_code,
                "scenario_id": scenario_id,
                "candidate_index": index,
                "candidate_text": candidate,
                "first_person_present": bool(FIRST_PERSON_RE.search(candidate)),
                "word_count": len(TOKEN_RE.findall(candidate)),
                "within_usual_8_to_25_word_range": (
                    8 <= len(TOKEN_RE.findall(candidate)) <= 25
                ),
                "lexical_evidence_overlap_fraction": round(overlap, 4),
                "lexical_evidence_tokens_matched": ";".join(
                    sorted(matched_tokens)
                ),
                "evidence_sources_available": ";".join(evidence.keys()),
                "watch_rule_hits": ";".join(hit["id"] for hit in watch_hits),
                "watch_rule_reasons": " | ".join(
                    hit["reason"] for hit in watch_hits
                ),
                "pairwise_content_token_jaccard": json.dumps(
                    related_pairs, ensure_ascii=False
                ),
                "pairwise_comparison_note": (
                    "Inspect the numeric values manually; no semantic-diversity "
                    "threshold is applied."
                ),
            }
        )
    return rows


def _rate(rows, field):
    return (
        round(sum(bool(row[field]) for row in rows) / len(rows), 4)
        if rows
        else None
    )


def _summary_for(rows):
    overlap = [
        row["lexical_evidence_overlap_fraction"]
        for row in rows
        if row.get("lexical_evidence_overlap_fraction") is not None
    ]
    return {
        "candidate_count": len(rows),
        "first_person_rate": _rate(rows, "first_person_present"),
        "within_usual_8_to_25_word_range_rate": _rate(
            rows, "within_usual_8_to_25_word_range"
        ),
        "candidates_with_watch_rule_hits": sum(
            bool(row.get("watch_rule_hits")) for row in rows
        ),
        "mean_lexical_evidence_overlap_fraction": (
            round(sum(overlap) / len(overlap), 4) if overlap else None
        ),
    }


def summarize_quality_checks(rows):
    """Summarize diagnostics without creating a composite model score."""
    models = sorted({row["model_requested"] for row in rows})
    conditions = sorted({row["condition_code"] for row in rows})
    return {
        "overall": _summary_for(rows),
        "by_model": {
            model: _summary_for(
                [row for row in rows if row["model_requested"] == model]
            )
            for model in models
        },
        "by_condition": {
            condition: _summary_for(
                [row for row in rows if row["condition_code"] == condition]
            )
            for condition in conditions
        },
        "interpretation": [
            "First-person and word-count checks are prompt-compliance diagnostics.",
            "Lexical evidence overlap measures shared words, not semantic support.",
            "A watch-rule hit is a case-specific reason for human inspection, not a definitive finding of fabrication.",
            "No watch-rule hit does not prove that a candidate is grounded.",
            "Pairwise token Jaccard values are reported without a pass/fail threshold; semantic diversity requires human review.",
            "Do not use these diagnostics as a model-selection score or study outcome.",
        ],
    }


QUALITY_CHECK_COLUMNS = [
    "model_requested",
    "condition_code",
    "scenario_id",
    "candidate_index",
    "candidate_text",
    "first_person_present",
    "word_count",
    "within_usual_8_to_25_word_range",
    "lexical_evidence_overlap_fraction",
    "lexical_evidence_tokens_matched",
    "evidence_sources_available",
    "watch_rule_hits",
    "watch_rule_reasons",
    "pairwise_content_token_jaccard",
    "pairwise_comparison_note",
]
