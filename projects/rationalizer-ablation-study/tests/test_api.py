import asyncio
import csv
import io
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from rationalizer_app import main, storage
from rationalizer_app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        storage,
        "settings",
        SimpleNamespace(database_path=str(tmp_path / "test-study.sqlite3")),
    )
    with TestClient(app) as test_client:
        yield test_client


def _authenticated_export_response(client):
    """Authenticate a test-only researcher before fetching the protected CSV."""
    original = main.settings
    main.settings = SimpleNamespace(
        **{
            **vars(original),
            "admin_username": "test-export-admin",
            "admin_password": "test-export-password",
            "admin_session_secret": "test-export-secret-" * 3,
        }
    )
    try:
        login = client.post(
            "/api/admin/login",
            json={"username": "test-export-admin", "password": "test-export-password"},
        )
        assert login.status_code == 200
        return client.get("/researcher/export.csv")
    finally:
        main.settings = original


def _save_payload(participant_code, trial, **overrides):
    payload = {
        "participant_code": participant_code,
        "condition": trial["condition_code"],
        "item_id": trial["item_id"],
        "item_text": "Synthetic test item",
        "rating": 4,
        "self_input_to_model": "",
        "pre_display_text": "",
        "final_text": "",
        "selected_rationales": ["Example suggestion"],
        "not_selected_rationales": ["Other suggestion"],
        "outcome_ratings": {"agency": 4, "effort": 3},
        "time_to_first_character_ms": None,
        "reflection_wait_ms": 15000,
        "generation_ms": 100,
        "elapsed_ms": 16000,
        "task_actions": [{"action": "synthetic_action"}],
        "task_duration_ms": 5000,
        "trial_position": trial["position"],
    }
    payload.update(overrides)
    return payload


def test_conditions_endpoint_exposes_only_the_current_trial_cue(client):
    assert client.get("/api/conditions").status_code == 422
    participant = "SYNTH-CUE-001"
    started = client.post("/api/session/start", json={"participant_code": participant})
    assert started.status_code == 200
    assigned_code = started.json()["schedule"][0]["condition_code"]

    response = client.get("/api/conditions", params={"participant_code": participant})
    assert response.status_code == 200
    cues = response.json()
    assert set(cues) == {assigned_code}
    assert set(cues[assigned_code]) == {"reflection_seconds", "guided_reflection"}
    assert cues[assigned_code]["reflection_seconds"] == 15
    assert response.json().get("rich_context") is None


def test_front_page_describes_user_outcomes_and_locked_session_flow(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "user-effects study prototype" in response.text
    assert "Start / resume session" in response.text
    assert (
        "Choose how much you agree with the statement. An explanation is optional."
        in response.text
    )
    assert "A moment to reflect." in response.text
    assert 'id="taskGoal"' not in response.text
    script = client.get("/static/js/app.js")
    assert script.status_code == 200
    assert 'textContent="Task goal: "+activeItem.goal' not in script.text
    assert "condition selector is a researcher control" not in response.text
    assert 'id="condition"' not in response.text
    assert 'id="item"' not in response.text


def test_start_session_assigns_and_resumes_same_schedule(client):
    first = client.post("/api/session/start", json={"participant_code": "SYNTH-API-01"})
    assert first.status_code == 200
    data = first.json()
    assert len(data["schedule"]) == 5
    assert data["next_index"] == 0
    assert data["schedule"][0]["condition_code"] in {"A0", "A1", "A2", "A3", "A4"}
    assert data["schedule"][0]["item_id"] is not None
    assert all(
        trial["condition_code"] is None and trial["item_id"] is None
        for trial in data["schedule"][1:]
    )
    second = client.post(
        "/api/session/start", json={"participant_code": "SYNTH-API-01"}
    )
    assert second.status_code == 200
    assert second.json()["schedule"] == data["schedule"]
    assert second.json()["next_index"] == 0



def test_public_session_views_hide_future_assignments_but_reveal_next_trial_after_save(client):
    participant = "SYNTH-BLINDING-01"
    started = client.post("/api/session/start", json={"participant_code": participant})
    assert started.status_code == 200
    public = started.json()
    internal = storage.get_session(participant)
    assert public["schedule"][0]["item_id"] == internal["schedule"][0]["item_id"]
    assert public["schedule"][0]["condition_code"] == internal["schedule"][0]["condition_code"]
    assert all(
        item["item_id"] is None and item["condition_code"] is None
        for item in public["schedule"][1:]
    )

    private_view = client.get(f"/api/session/{participant}")
    assert private_view.status_code == 200
    assert private_view.json()["schedule"][1]["condition_code"] is None

    saved = client.post("/api/response", json=_save_payload(participant, internal["schedule"][0]))
    assert saved.status_code == 200
    updated_public = saved.json()["session"]
    assert updated_public["next_index"] == 1
    assert updated_public["schedule"][1]["item_id"] == internal["schedule"][1]["item_id"]
    assert updated_public["schedule"][1]["condition_code"] == internal["schedule"][1]["condition_code"]
    assert all(
        item["item_id"] is None and item["condition_code"] is None
        for item in updated_public["schedule"][2:]
    )

def test_events_and_response_must_match_current_assigned_trial(client):
    participant = "SYNTH-API-02"
    started = client.post("/api/session/start", json={"participant_code": participant})
    assert started.status_code == 200
    trial = started.json()["schedule"][0]
    wrong_condition = next(
        code
        for code in ("A0", "A1", "A2", "A3", "A4")
        if code != trial["condition_code"]
    )
    invalid_event = client.post(
        "/api/event",
        json={
            "participant_code": participant,
            "condition": wrong_condition,
            "item_id": trial["item_id"],
            "event_type": "synthetic",
            "payload": {},
        },
    )
    assert invalid_event.status_code == 409

    invalid_response = client.post(
        "/api/response",
        json=_save_payload(participant, trial, condition=wrong_condition),
    )
    assert invalid_response.status_code == 409

    valid_event = client.post(
        "/api/event",
        json={
            "participant_code": participant,
            "condition": trial["condition_code"],
            "item_id": trial["item_id"],
            "event_type": "synthetic",
            "payload": {},
        },
    )
    assert valid_event.status_code == 200

    response = client.post("/api/response", json=_save_payload(participant, trial))
    assert response.status_code == 200
    assert response.json()["derived"]["rationale_participation"] is True
    assert response.json()["derived"]["participation_category"] == "suggestions_only"
    assert response.json()["session"]["next_index"] == 1

    duplicate = client.post("/api/response", json=_save_payload(participant, trial))
    assert duplicate.status_code == 409


def test_blank_text_and_no_selected_suggestions_are_not_counted_as_final_participation(
    client,
):
    participant = "SYNTH-API-03"
    started = client.post("/api/session/start", json={"participant_code": participant})
    trial = started.json()["schedule"][0]
    response = client.post(
        "/api/response",
        json=_save_payload(
            participant,
            trial,
            final_text="",
            selected_rationales=[],
            not_selected_rationales=["Candidate A", "Candidate B"],
            outcome_ratings={"agency": "NA", "effort": None},
        ),
    )
    assert response.status_code == 200
    assert response.json()["derived"]["rationale_participation"] is False
    assert response.json()["derived"]["selected_suggestion_count"] == 0


def test_session_feedback_requires_all_five_trials(client):
    participant = "SYNTH-API-04"
    started = client.post("/api/session/start", json={"participant_code": participant})
    assert started.status_code == 200
    feedback = client.post(
        "/api/session/feedback",
        json={"participant_code": participant, "answers": {"other": "synthetic"}},
    )
    assert feedback.status_code == 409
    session = started.json()
    for trial in storage.get_session(participant)["schedule"]:
        response = client.post("/api/response", json=_save_payload(participant, trial))
        assert response.status_code == 200
        session = response.json()["session"]
    assert session["complete"] is True
    feedback = client.post(
        "/api/session/feedback",
        json={"participant_code": participant, "answers": {"other": "synthetic"}},
    )
    assert feedback.status_code == 200


def test_model_status_endpoint_is_available_and_does_not_claim_research_readiness(
    client,
):
    response = client.get("/api/model/status")
    assert response.status_code == 200
    payload = response.json()
    assert "provider" in payload
    assert payload["ready_for_research"] is False


def test_export_csv_contains_five_synthetic_response_rows_and_ingests_into_analysis(
    client, tmp_path
):
    import csv
    import io

    participant = "SYNTH-API-EXPORT"
    started = client.post("/api/session/start", json={"participant_code": participant})
    assert started.status_code == 200
    for trial in storage.get_session(participant)["schedule"]:
        response = client.post(
            "/api/response",
            json=_save_payload(
                participant,
                trial,
                final_text="Synthetic final text" if trial["position"] % 2 == 0 else "",
                selected_rationales=["Synthetic suggestion"]
                if trial["position"] % 2 == 1
                else [],
            ),
        )
        assert response.status_code == 200
    exported = _authenticated_export_response(client)
    assert exported.status_code == 200
    rows = list(csv.DictReader(io.StringIO(exported.text)))
    response_rows = [
        row
        for row in rows
        if row["participant_code"] == participant and row["event_type"] == "response"
    ]
    assert len(response_rows) == 5

    # Verify the real CSV-to-analysis ingestion path on synthetic test data.
    from analysis.analysis_template import load_events, response_table

    export_path = tmp_path / "synthetic_export.csv"
    export_path.write_text(exported.text, encoding="utf-8")
    events = load_events(export_path)
    responses = response_table(events)
    participant_responses = responses.loc[responses["participant_code"] == participant]
    assert len(participant_responses) == 5
    assert participant_responses["rationale_participation_derived"].notna().all()


def _export_event_rows(client, participant_code):
    rows = list(csv.DictReader(io.StringIO(_authenticated_export_response(client).text)))
    return [row for row in rows if row["participant_code"] == participant_code]


def _synthetic_generation_request(participant_code, trial, **overrides):
    payload = {
        "participant_code": participant_code,
        "condition": trial["condition_code"],
        "item_id": trial["item_id"],
        "item_text": "Synthetic test item",
        "rating": 4,
        "task_context": "Synthetic test context.",
        "behavior_notes": "Synthetic test action.",
        "self_input": "",
    }
    payload.update(overrides)
    return payload


def test_speculative_generation_is_not_logged_until_committed(client, monkeypatch):
    async def fake_generate(req, condition):
        return [
            "Synthetic rationale one.",
            "Synthetic rationale two.",
            "Synthetic rationale three.",
        ], {"provider": "mock", "model": "mock-v1", "study_data_eligible": False}

    monkeypatch.setattr(main, "generate", fake_generate)
    participant = "SYNTH-SPEC-COMMIT"
    session = client.post(
        "/api/session/start", json={"participant_code": participant}
    ).json()
    trial = session["schedule"][0]
    generation_id = "SYNTH-GEN-COMMIT-001"

    response = client.post(
        "/api/generate",
        json=_synthetic_generation_request(
            participant, trial, speculative=True, generation_id=generation_id
        ),
    )
    assert response.status_code == 200
    assert response.json()["generation_id"] == generation_id
    assert response.json()["rationales"][0] == "Synthetic rationale one."
    assert not [
        row
        for row in _export_event_rows(client, participant)
        if row["event_type"] == "generation"
    ]

    committed = client.post(
        "/api/generate/commit",
        json={
            "participant_code": participant,
            "condition": trial["condition_code"],
            "item_id": trial["item_id"],
            "generation_id": generation_id,
        },
    )
    assert committed.status_code == 200
    assert committed.json()["committed"] is True
    generation_rows = [
        row
        for row in _export_event_rows(client, participant)
        if row["event_type"] == "generation"
    ]
    assert len(generation_rows) == 1
    import json

    payload = json.loads(generation_rows[0]["payload_json"])
    assert payload["self_input_to_model"] == ""


def test_cancelled_speculative_result_is_discarded_without_generation_event(
    client, monkeypatch
):
    async def fake_generate(req, condition):
        return [
            "Synthetic rationale one.",
            "Synthetic rationale two.",
            "Synthetic rationale three.",
        ], {"provider": "mock", "model": "mock-v1", "study_data_eligible": False}

    monkeypatch.setattr(main, "generate", fake_generate)
    participant = "SYNTH-SPEC-CANCEL"
    session = client.post(
        "/api/session/start", json={"participant_code": participant}
    ).json()
    trial = session["schedule"][0]
    generation_id = "SYNTH-GEN-CANCEL-001"

    response = client.post(
        "/api/generate",
        json=_synthetic_generation_request(
            participant, trial, speculative=True, generation_id=generation_id
        ),
    )
    assert response.status_code == 200
    cancelled = client.post(
        "/api/generate/cancel",
        json={
            "participant_code": participant,
            "condition": trial["condition_code"],
            "item_id": trial["item_id"],
            "generation_id": generation_id,
        },
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["pending_result_discarded"] is True
    committed = client.post(
        "/api/generate/commit",
        json={
            "participant_code": participant,
            "condition": trial["condition_code"],
            "item_id": trial["item_id"],
            "generation_id": generation_id,
        },
    )
    assert committed.status_code == 409
    assert not [
        row
        for row in _export_event_rows(client, participant)
        if row["event_type"] == "generation"
    ]


def test_cancel_tombstone_rejects_late_speculative_request(client, monkeypatch):
    async def fake_generate(req, condition):
        return [
            "Synthetic rationale one.",
            "Synthetic rationale two.",
            "Synthetic rationale three.",
        ], {"provider": "mock", "model": "mock-v1", "study_data_eligible": False}

    monkeypatch.setattr(main, "generate", fake_generate)
    participant = "SYNTH-SPEC-LATE"
    session = client.post(
        "/api/session/start", json={"participant_code": participant}
    ).json()
    trial = session["schedule"][0]
    generation_id = "SYNTH-GEN-LATE-001"

    cancelled = client.post(
        "/api/generate/cancel",
        json={
            "participant_code": participant,
            "condition": trial["condition_code"],
            "item_id": trial["item_id"],
            "generation_id": generation_id,
        },
    )
    assert cancelled.status_code == 200
    late = client.post(
        "/api/generate",
        json=_synthetic_generation_request(
            participant, trial, speculative=True, generation_id=generation_id
        ),
    )
    assert late.status_code == 409
    assert not [
        row
        for row in _export_event_rows(client, participant)
        if row["event_type"] == "generation"
    ]


def test_cancel_active_speculative_generation_cancels_inflight_task(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        storage,
        "settings",
        SimpleNamespace(database_path=str(tmp_path / "active-cancel-test.sqlite3")),
    )
    started_events = []

    async def blocking_generate(req, condition):
        started_events[0].set()
        await asyncio.Event().wait()
        return [], {}

    monkeypatch.setattr(main, "generate", blocking_generate)

    async def run():
        started_events.append(asyncio.Event())
        transport = httpx.ASGITransport(app=main.app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://test"
        ) as client:
            participant = "SYNTH-ACTIVE-CANCEL"
            session_response = await client.post(
                "/api/session/start", json={"participant_code": participant}
            )
            assert session_response.status_code == 200
            trial = session_response.json()["schedule"][0]
            generation_id = "SYNTH-GEN-ACTIVE-001"
            generation_task = asyncio.create_task(
                client.post(
                    "/api/generate",
                    json=_synthetic_generation_request(
                        participant,
                        trial,
                        speculative=True,
                        generation_id=generation_id,
                    ),
                )
            )
            await asyncio.wait_for(started_events[0].wait(), timeout=2)
            cancel_response = await client.post(
                "/api/generate/cancel",
                json={
                    "participant_code": participant,
                    "condition": trial["condition_code"],
                    "item_id": trial["item_id"],
                    "generation_id": generation_id,
                },
            )
            assert cancel_response.status_code == 200
            assert cancel_response.json()["in_flight"] is True
            result = await asyncio.wait_for(
                asyncio.gather(generation_task, return_exceptions=True), timeout=2
            )
            assert isinstance(result[0], asyncio.CancelledError)
            original_settings = main.settings
            main.settings = SimpleNamespace(
                **{
                    **vars(original_settings),
                    "admin_username": "test-export-admin",
                    "admin_password": "test-export-password",
                    "admin_session_secret": "test-export-secret-" * 3,
                }
            )
            try:
                login = await client.post(
                    "/api/admin/login",
                    json={"username": "test-export-admin", "password": "test-export-password"},
                )
                assert login.status_code == 200
                exported = await client.get("/researcher/export.csv")
                assert exported.status_code == 200
            finally:
                main.settings = original_settings
            rows = list(csv.DictReader(io.StringIO(exported.text)))
            assert not [
                row
                for row in rows
                if row["participant_code"] == participant
                and row["event_type"] == "generation"
            ]

    asyncio.run(run())


def _configure_test_admin(monkeypatch, *, enabled=True):
    monkeypatch.setattr(
        main,
        "settings",
        SimpleNamespace(
            admin_username="study-admin" if enabled else "",
            admin_password="test-only-password" if enabled else "",
            admin_session_secret=("test-secret-" * 5) if enabled else "",
        ),
    )


def test_admin_api_requires_login_and_is_disabled_without_environment_credentials(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch, enabled=False)
    status = client.get("/api/admin/status")
    assert status.status_code == 200
    assert status.json()["enabled"] is False
    assert status.json()["authenticated"] is False

    private = client.get("/api/admin/participants")
    assert private.status_code == 401
    assert client.get("/researcher/export.csv").status_code == 401
    login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert login.status_code == 503


def test_admin_can_inspect_read_only_details_and_reset_test_accounts_only(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    synthetic = "SYNTHETIC-ADMIN-RESET"
    started = client.post("/api/session/start", json={"participant_code": synthetic})
    assert started.status_code == 200
    first_trial = started.json()["schedule"][0]
    saved = client.post(
        "/api/response",
        json=_save_payload(
            synthetic, first_trial, rating=5, final_text="Synthetic final answer"
        ),
    )
    assert saved.status_code == 200

    real_code = "REAL-PARTICIPANT-01"
    real_session = client.post(
        "/api/session/start", json={"participant_code": real_code}
    )
    assert real_session.status_code == 200

    unauthenticated = client.get("/api/admin/participants")
    assert unauthenticated.status_code == 401
    bad_login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "wrong-password"},
    )
    assert bad_login.status_code == 401
    good_login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert good_login.status_code == 200
    assert good_login.json()["authenticated"] is True

    overview = client.get("/api/admin/participants")
    assert overview.status_code == 200
    target = next(
        p for p in overview.json()["participants"] if p["participant_code"] == synthetic
    )
    assert target["is_test_account"] is True
    assert target["responses_saved"] == 1
    assert target["next_index"] == 1

    detail_response = client.get("/api/admin/participants/" + synthetic)
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["responses"][0]["payload"]["rating"] == 5
    assert detail["responses"][0]["payload"]["final_text"] == "Synthetic final answer"
    admin_mutation = client.put(
        "/api/admin/participants/" + synthetic,
        json={"rating": 1, "final_text": "forged"},
    )
    assert admin_mutation.status_code == 405

    invalid_confirmation = client.post(
        "/api/admin/participants/" + synthetic + "/reset",
        json={"confirmation": "not the required phrase"},
    )
    assert invalid_confirmation.status_code == 400
    assert client.get("/api/session/" + synthetic).status_code == 200

    forbidden_reset = client.post(
        "/api/admin/participants/" + real_code + "/reset",
        json={"confirmation": "RESET " + real_code},
    )
    assert forbidden_reset.status_code == 403
    assert client.get("/api/session/" + real_code).status_code == 200

    reset = client.post(
        "/api/admin/participants/" + synthetic + "/reset",
        json={"confirmation": "RESET " + synthetic},
    )
    assert reset.status_code == 200
    assert reset.json()["reset"] is True
    assert reset.json()["events_deleted"] >= 1
    assert client.get("/api/session/" + synthetic).status_code == 404
    audit = client.get("/api/admin/audit")
    assert audit.status_code == 200
    entry = next(
        row
        for row in audit.json()["entries"]
        if row["target_participant_code"] == synthetic
    )
    assert entry["admin_username"] == "study-admin"
    assert entry["action"] == "reset_test_participant"


def test_participant_can_revise_a_saved_response_without_changing_task_history_or_progress(
    client,
):
    participant = "SYNTH-REVISION-001"
    started = client.post("/api/session/start", json={"participant_code": participant})
    trial = started.json()["schedule"][0]
    original = _save_payload(
        participant,
        trial,
        rating=3,
        final_text="Original text",
        task_actions=[{"action": "original_task_action"}],
        task_duration_ms=1234,
    )
    saved = client.post("/api/response", json=original)
    assert saved.status_code == 200
    assert saved.json()["session"]["next_index"] == 1

    revised_request = _save_payload(
        participant,
        trial,
        rating=6,
        final_text="Corrected text",
        task_actions=[{"action": "should_not_replace_task_history"}],
        task_duration_ms=9999,
    )
    revised = client.post("/api/response/revise", json=revised_request)
    assert revised.status_code == 200
    assert revised.json()["revised"] is True
    assert revised.json()["revision_number"] == 1
    assert revised.json()["supersedes_event_id"] >= 1
    assert revised.json()["session"]["next_index"] == 1

    history = client.get("/api/session/" + participant + "/responses")
    assert history.status_code == 200
    response = history.json()["responses"][0]
    assert response["event_type"] == "response_revision"
    assert response["payload"]["rating"] == 6
    assert response["payload"]["final_text"] == "Corrected text"
    assert response["payload"]["task_actions"] == [{"action": "original_task_action"}]
    assert response["payload"]["task_duration_ms"] == 1234
    rows = _export_event_rows(client, participant)
    assert len([row for row in rows if row["event_type"] == "response"]) == 1
    assert len([row for row in rows if row["event_type"] == "response_revision"]) == 1


def test_admin_registration_is_authenticated_unique_and_does_not_start_session(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    assert client.post(
        "/api/admin/participants/register",
        json={"participant_code": "P001"},
    ).status_code == 401

    login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert login.status_code == 200

    registered = client.post(
        "/api/admin/participants/register",
        json={"participant_code": "P001"},
    )
    assert registered.status_code == 200
    body = registered.json()
    assert body["participant_code"] == "P001"
    assert body["status"] == "registered"
    assert "schedule" not in body
    assert storage.get_session("P001") is None

    duplicate = client.post(
        "/api/admin/participants/register",
        json={"participant_code": "P001"},
    )
    assert duplicate.status_code == 409

    overview = client.get("/api/admin/participants")
    assert overview.status_code == 200
    participant = next(
        row for row in overview.json()["participants"]
        if row["participant_code"] == "P001"
    )
    assert participant["status"] == "registered"
    assert participant["responses_saved"] == 0
    assert participant["registered_by"] == "study-admin"
    detail = client.get("/api/admin/participants/P001")
    assert detail.status_code == 200
    assert detail.json()["registration"]["registered_by"] == "study-admin"
    assert detail.json()["session"] is None
    assert detail.json()["responses"] == []


def test_admin_condition_summary_uses_saved_response_denominators_and_four_patterns(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert login.status_code == 200

    participant = "SYNTH-SUMMARY-001"
    started = client.post("/api/session/start", json={"participant_code": participant})
    trial = started.json()["schedule"][0]
    saved = client.post(
        "/api/response",
        json=_save_payload(
            participant,
            trial,
            rating=5,
            final_text="Synthetic participant text",
            selected_rationales=["Synthetic selected suggestion"],
            outcome_ratings={"agency": 6, "effort": 3},
        ),
    )
    assert saved.status_code == 200

    summary_response = client.get("/api/admin/summary")
    assert summary_response.status_code == 200
    summary = summary_response.json()
    assert summary["responses_used"] == 1
    assert "OR" in summary["definition"]
    condition = next(
        item for item in summary["conditions"]
        if item["condition_code"] == trial["condition_code"]
    )
    assert condition["n"] == 1
    assert condition["participated"] == 1
    assert condition["participation_rate"] == 1.0
    assert condition["patterns"]["both"] == 1
    assert sum(condition["patterns"].values()) == 1
    assert condition["ratings"] == {"5": 1}
    assert condition["experience"]["agency"] == {"n": 1, "mean": 6.0}
    assert condition["experience"]["effort"] == {"n": 1, "mean": 3.0}
    task = next(item for item in summary["tasks"] if item["item_id"] == trial["item_id"])
    assert task["n"] == 1
    assert task["mean_rating"] == 5.0
    assert task["ratings"] == {"5": 1}


def test_admin_json_export_is_protected_and_contains_registry_and_events(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    assert client.get("/researcher/export.json").status_code == 401
    login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert login.status_code == 200

    registered = client.post(
        "/api/admin/participants/register",
        json={"participant_code": "PJSON01"},
    )
    assert registered.status_code == 200
    started = client.post("/api/session/start", json={"participant_code": "PJSON01"})
    assert started.status_code == 200
    exported = client.get("/researcher/export.json")
    assert exported.status_code == 200
    assert exported.headers["content-disposition"].find("study_backup.json") >= 0
    backup = exported.json()
    assert backup["schema_version"] == 1
    assert any(
        row["participant_code"] == "PJSON01"
        for row in backup["registered_participants"]
    )
    assert isinstance(backup["events"], list)
    assert len(backup["sessions"]) == 1
    assert backup["sessions"][0]["participant_code"] == "PJSON01"
    assert len(backup["sessions"][0]["schedule"]) == 5
    assert backup["sessions"][0]["next_index"] == 0


def test_admin_can_prepare_registered_schedule_once_and_participant_sees_only_current_trial(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    login = client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert login.status_code == 200
    assert client.post(
        "/api/admin/participants/UNKNOWN/prepare", json={}
    ).status_code == 404

    register = client.post(
        "/api/admin/participants/register",
        json={"participant_code": "P-PREPARE-01"},
    )
    assert register.status_code == 200
    prepared = client.post("/api/admin/participants/P-PREPARE-01/prepare", json={})
    assert prepared.status_code == 200
    body = prepared.json()
    assert body["new_schedule_allocated"] is True
    schedule = body["session"]["schedule"]
    assert len(schedule) == 5
    assert {trial["condition_code"] for trial in schedule} == {"A0", "A1", "A2", "A3", "A4"}
    assert len({trial["item_id"] for trial in schedule}) == 5

    repeated = client.post("/api/admin/participants/P-PREPARE-01/prepare", json={})
    assert repeated.status_code == 200
    assert repeated.json()["new_schedule_allocated"] is False
    assert repeated.json()["session"]["schedule"] == schedule

    participant_view = client.post(
        "/api/session/start", json={"participant_code": "P-PREPARE-01"}
    )
    assert participant_view.status_code == 200
    public_schedule = participant_view.json()["schedule"]
    assert public_schedule[0]["condition_code"] == schedule[0]["condition_code"]
    assert all(
        item["condition_code"] is None and item["item_id"] is None
        for item in public_schedule[1:]
    )
    events = storage.export_rows()
    starts = [
        row for row in events
        if row["participant_code"] == "P-PREPARE-01"
        and row["event_type"] == "session_started"
    ]
    assert len(starts) == 1


def test_registered_but_unprepared_participant_can_start_without_manual_assignment(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    assert client.post(
        "/api/admin/participants/register",
        json={"participant_code": "P-SELFSTART-01"},
    ).status_code == 200
    started = client.post(
        "/api/session/start", json={"participant_code": "P-SELFSTART-01"}
    )
    assert started.status_code == 200
    assert len(started.json()["schedule"]) == 5
    assert all(
        item["condition_code"] is None for item in started.json()["schedule"][1:]
    )


def test_admin_technical_issue_log_is_authenticated_and_uses_fixed_categories(
    client, monkeypatch
):
    _configure_test_admin(monkeypatch)
    participant = "P-ISSUE-01"
    assert client.post(
        f"/api/admin/participants/{participant}/issues",
        json={"category": "interface_error"},
    ).status_code == 401

    client.post(
        "/api/admin/login",
        json={"username": "study-admin", "password": "test-only-password"},
    )
    client.post(
        "/api/admin/participants/register",
        json={"participant_code": participant},
    )
    assert client.post(
        f"/api/admin/participants/{participant}/issues",
        json={"category": "interface_error"},
    ).status_code == 409

    client.post("/api/session/start", json={"participant_code": participant})
    invalid = client.post(
        f"/api/admin/participants/{participant}/issues",
        json={"category": "participant_name_or_note"},
    )
    assert invalid.status_code == 422

    saved = client.post(
        f"/api/admin/participants/{participant}/issues",
        json={"category": "interface_error"},
    )
    assert saved.status_code == 200
    detail = client.get(f"/api/admin/participants/{participant}").json()
    issue = next(
        item for item in detail["events"]
        if item["event_type"] == "researcher_technical_issue"
    )
    assert issue["payload"] == {
        "category": "interface_error",
        "recorded_by": "study-admin",
    }
    audit = client.get("/api/admin/audit").json()["entries"]
    assert any(
        row["action"] == "record_technical_issue"
        and row["target_participant_code"] == participant
        for row in audit
    )
