"""Synthetic-only end-to-end smoke test for the configured local Ollama model.

Run the FastAPI app separately with RATIONALIZER_GENERATOR=ollama and an isolated
RATIONALIZER_DB. This script uses a uniquely named synthetic session, makes one
real /api/generate request, and verifies the persisted generation event in CSV
export. It does not complete a trial and never makes research data eligible.
"""

import argparse
import csv
import io
import json
from datetime import UTC, datetime

import httpx

from rationalizer_app.config import settings

EXPECTED_MODEL = "llama3.2:3b"
DEFAULT_APP_URL = "http://127.0.0.1:8000"


def synthetic_code() -> str:
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return "SYNTHETIC-OLLAMA-" + stamp


def run_smoke_test(
    client: httpx.Client,
    base_url: str = DEFAULT_APP_URL,
    expected_model: str = EXPECTED_MODEL,
    participant_code: str | None = None,
    admin_username: str | None = None,
    admin_password: str | None = None,
) -> dict:
    """Validate model status, one generation, and persisted synthetic event."""
    base_url = base_url.rstrip("/")
    participant_code = participant_code or synthetic_code()

    # The event export is intentionally protected. Authenticate this separate
    # HTTP client instead of relying on a researcher session in the browser.
    if not admin_username or not admin_password:
        raise RuntimeError(
            "Researcher export verification requires admin credentials. Set "
            "RATIONALIZER_ADMIN_USERNAME and RATIONALIZER_ADMIN_PASSWORD in .env, "
            "and configure RATIONALIZER_ADMIN_SESSION_SECRET for the app."
        )
    login_response = client.post(
        base_url + "/api/admin/login",
        json={"username": admin_username, "password": admin_password},
    )
    if login_response.status_code != 200:
        raise RuntimeError(
            "Researcher login failed with HTTP "
            f"{login_response.status_code}. Check that the admin credentials in "
            "this terminal match the running app and that admin authentication "
            "is enabled in .env."
        )
    if not login_response.json().get("authenticated"):
        raise RuntimeError("Researcher login did not establish an authenticated session.")

    response = client.get(base_url + "/api/model/status")
    response.raise_for_status()
    status = response.json()
    expected_status = (
        status.get("provider") == "ollama"
        and status.get("configured_model") == expected_model
        and status.get("ollama_reachable") is True
        and status.get("configured_model_installed") is True
        and status.get("ready_for_synthetic_testing") is True
        and status.get("ready_for_research") is False
    )
    if not expected_status:
        raise RuntimeError(
            "Ollama status is not ready for this synthetic test: "
            + json.dumps(status, sort_keys=True)
        )

    response = client.post(
        base_url + "/api/session/start",
        json={"participant_code": participant_code},
    )
    response.raise_for_status()
    session = response.json()
    schedule = session.get("schedule", [])
    index = session.get("next_index", 0)
    if not schedule or not isinstance(index, int) or index >= len(schedule):
        raise RuntimeError("Synthetic session did not return a current assigned trial.")
    trial = schedule[index]
    condition = trial.get("condition_code")
    item_id = trial.get("item_id")
    if not condition or not item_id:
        raise RuntimeError("Assigned synthetic trial is missing its condition or item.")

    response = client.post(
        base_url + "/api/generate",
        json={
            "participant_code": participant_code,
            "condition": condition,
            "item_id": item_id,
            "item_text": "The fictional interface was easy to understand.",
            "rating": 4,
            "scale_labels": "1 = strongly disagree; 7 = strongly agree",
            "task_context": "SYNTHETIC_SMOKE_CONTEXT: fictional interface used only to test local generation.",
            "behavior_notes": "SYNTHETIC_SMOKE_ACTION: clicked a fictional control and inspected feedback.",
            "self_input": "SYNTHETIC_SMOKE_INPUT: The feedback was clear.",
            "chosen_rationales": [],
            "rejected_rationales": [],
        },
    )
    response.raise_for_status()
    result = response.json()
    rationales = result.get("rationales")
    metadata = result.get("generator", {})
    if (
        not isinstance(rationales, list)
        or len(rationales) != 3
        or not all(isinstance(value, str) and value.strip() for value in rationales)
    ):
        raise RuntimeError(
            "Generation did not return exactly three non-empty rationale strings."
        )
    if metadata.get("provider") != "ollama" or metadata.get("model") != expected_model:
        raise RuntimeError(
            "Generation returned unexpected provider/model metadata: "
            + json.dumps(metadata, sort_keys=True)
        )
    if metadata.get("study_data_eligible") is not False:
        raise RuntimeError(
            "Ollama synthetic output must remain marked study_data_eligible=false."
        )
    generation_ms = result.get("generation_ms")
    if not isinstance(generation_ms, int) or generation_ms < 0:
        raise RuntimeError(
            "Generation endpoint did not return non-negative integer latency."
        )

    response = client.get(base_url + "/researcher/export.csv")
    response.raise_for_status()
    found = False
    for row in csv.DictReader(io.StringIO(response.text)):
        if (
            row.get("participant_code") != participant_code
            or row.get("event_type") != "generation"
        ):
            continue
        try:
            payload = json.loads(row.get("payload_json", "{}"))
        except json.JSONDecodeError:
            continue
        saved_meta = payload.get("generator", {})
        if (
            saved_meta.get("provider") == "ollama"
            and saved_meta.get("model") == expected_model
        ):
            saved_rationales = payload.get("rationales")
            found = isinstance(saved_rationales, list) and len(saved_rationales) == 3
            if found:
                break
    if not found:
        raise RuntimeError(
            "Could not find the matching Ollama generation event in CSV export."
        )

    return {
        "status": "passed",
        "synthetic_only": True,
        "ready_for_research": False,
        "provider": metadata["provider"],
        "model": metadata["model"],
        "condition_tested": condition,
        "item_id_tested": item_id,
        "rationale_count": len(rationales),
        "rationales": rationales,
        "generation_ms": generation_ms,
        "generation_event_exported": True,
        "participant_code": participant_code,
        "note": "One synthetic generation event was tested; no study trial was completed.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-url", default=DEFAULT_APP_URL, help="Base URL of the local FastAPI app."
    )
    parser.add_argument(
        "--timeout", type=float, default=120.0, help="HTTP timeout in seconds."
    )
    args = parser.parse_args()
    try:
        with httpx.Client(timeout=args.timeout) as client:
            result = run_smoke_test(
                client,
                base_url=args.base_url,
                admin_username=settings.admin_username,
                admin_password=settings.admin_password,
            )
    except Exception as exc:
        raise SystemExit(
            f"Ollama synthetic smoke test FAILED: {type(exc).__name__}: {exc}"
        ) from exc
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
