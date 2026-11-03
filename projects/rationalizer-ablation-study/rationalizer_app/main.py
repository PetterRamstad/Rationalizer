import asyncio
import csv
import hashlib
import hmac
import io
import time
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .conditions import CONDITIONS, get_condition
from .config import settings
from .generator import build_prompt, generate
from .schemas import (
    AdminLoginRequest,
    AdminRegisterParticipantRequest,
    AdminResetRequest,
    AdminTechnicalIssueRequest,
    EventRequest,
    GenerateRequest,
    GenerationControlRequest,
    SaveResponseRequest,
    SessionFeedbackRequest,
    StartSessionRequest,
)
from .storage import (
    admin_audit_rows,
    admin_condition_summary,
    admin_list_participants,
    admin_register_participant,
    admin_session_backup_rows,
    admin_participant_detail,
    admin_prepare_participant_session,
    admin_record_technical_issue,
    export_rows,
    get_current_trial,
    get_or_create_session,
    get_session,
    get_session_responses,
    log_event,
    reset_test_participant,
    revise_session_response,
    save_session_response,
    session_has_started,
)

app = FastAPI(title="Rationalizer User-Effects Ablation Study Prototype")
STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")


# Speculative outputs are kept pending until explicitly committed by the UI.
_ACTIVE_GENERATIONS: dict[str, dict] = {}
_PENDING_GENERATIONS: dict[str, dict] = {}
_CANCELLED_GENERATIONS: dict[str, dict] = {}
_GENERATION_STATE_TTL_SECONDS = 600


def _generation_scope(value) -> dict:
    return {
        "participant_code": value.participant_code,
        "condition": value.condition,
        "item_id": value.item_id,
    }


def _scope_matches(left: dict, right: dict) -> bool:
    return all(
        left.get(key) == right.get(key)
        for key in ("participant_code", "condition", "item_id")
    )


def _prune_generation_state() -> None:
    cutoff = time.monotonic() - _GENERATION_STATE_TTL_SECONDS
    for collection in (_PENDING_GENERATIONS, _CANCELLED_GENERATIONS):
        for generation_id, entry in list(collection.items()):
            if entry.get("created_at", 0) < cutoff:
                collection.pop(generation_id, None)


def _admin_enabled() -> bool:
    return bool(
        settings.admin_username
        and settings.admin_password
        and len(settings.admin_session_secret) >= 32
    )


_ADMIN_COOKIE = "rationalizer_admin"
_ADMIN_SESSION_SECONDS = 8 * 60 * 60


def _admin_signature(expiry: str) -> str:
    message = f"{settings.admin_username}:{expiry}".encode()
    return hmac.new(
        settings.admin_session_secret.encode("utf-8"), message, hashlib.sha256
    ).hexdigest()


def _authenticated_admin(request: Request) -> str | None:
    if not _admin_enabled():
        return None
    token = request.cookies.get(_ADMIN_COOKIE, "")
    try:
        expiry, signature = token.split(".", 1)
        if int(expiry) <= int(time.time()):
            return None
    except (ValueError, TypeError):
        return None
    if not hmac.compare_digest(signature, _admin_signature(expiry)):
        return None
    return settings.admin_username


def _require_admin(request: Request) -> str:
    username = _authenticated_admin(request)
    if username is None:
        raise HTTPException(status_code=401, detail="Admin login required.")
    return username


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC / "index.html").read_text(encoding="utf-8")


@app.get("/admin", response_class=HTMLResponse)
def admin_page():
    return (STATIC / "admin.html").read_text(encoding="utf-8")


@app.get("/api/admin/status")
def admin_status(request: Request):
    username = _authenticated_admin(request)
    return {
        "enabled": _admin_enabled(),
        "authenticated": username is not None,
        "username": username,
    }


@app.post("/api/admin/login")
def admin_login(req: AdminLoginRequest, request: Request, response: Response):
    if not _admin_enabled():
        raise HTTPException(
            status_code=503,
            detail="Admin access is disabled. Configure RATIONALIZER_ADMIN_USERNAME, RATIONALIZER_ADMIN_PASSWORD and a 32+ character RATIONALIZER_ADMIN_SESSION_SECRET.",
        )
    username_ok = hmac.compare_digest(req.username, settings.admin_username)
    password_ok = hmac.compare_digest(req.password, settings.admin_password)
    if not (username_ok and password_ok):
        raise HTTPException(
            status_code=401, detail="Invalid admin username or password."
        )
    expiry = str(int(time.time()) + _ADMIN_SESSION_SECONDS)
    token = expiry + "." + _admin_signature(expiry)
    response.set_cookie(
        _ADMIN_COOKIE,
        token,
        max_age=_ADMIN_SESSION_SECONDS,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="strict",
        path="/",
    )
    return {"authenticated": True, "username": settings.admin_username}


@app.post("/api/admin/logout")
def admin_logout(response: Response):
    response.delete_cookie(_ADMIN_COOKIE, path="/", httponly=True, samesite="strict")
    return {"logged_out": True}


@app.get("/api/admin/participants")
def admin_participants(request: Request):
    _require_admin(request)
    return {"participants": admin_list_participants()}


@app.post("/api/admin/participants/register")
def admin_register(req: AdminRegisterParticipantRequest, request: Request):
    username = _require_admin(request)
    try:
        return admin_register_participant(req.participant_code, username)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/admin/summary")
def admin_summary(request: Request):
    _require_admin(request)
    return admin_condition_summary()


@app.post("/api/admin/participants/{participant_code}/issues")
def admin_record_issue(
    participant_code: str,
    req: AdminTechnicalIssueRequest,
    request: Request,
):
    username = _require_admin(request)
    try:
        return admin_record_technical_issue(participant_code, req.category, username)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.post("/api/admin/participants/{participant_code}/prepare")
def admin_prepare_session(participant_code: str, request: Request):
    username = _require_admin(request)
    try:
        session, created = admin_prepare_participant_session(participant_code, username)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"prepared": True, "new_schedule_allocated": created, "session": session}


@app.get("/api/admin/participants/{participant_code}")
def admin_participant(participant_code: str, request: Request):
    _require_admin(request)
    detail = admin_participant_detail(participant_code)
    if detail is None:
        raise HTTPException(status_code=404, detail="Participant not found.")
    return detail


@app.post("/api/admin/participants/{participant_code}/reset")
def admin_reset_participant(
    participant_code: str,
    req: AdminResetRequest,
    request: Request,
):
    username = _require_admin(request)
    # Keep destructive operations strictly scoped to named synthetic/test accounts.
    from .storage import is_test_participant_code

    if not is_test_participant_code(participant_code):
        raise HTTPException(
            status_code=403,
            detail="Only synthetic/test-prefixed accounts may be reset.",
        )
    if req.confirmation != f"RESET {participant_code}":
        raise HTTPException(
            status_code=400,
            detail=f"Confirmation must exactly match: RESET {participant_code}",
        )
    try:
        result = reset_test_participant(participant_code, username)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return {"reset": True, "participant_code": participant_code, **result}


@app.get("/api/admin/audit")
def admin_audit(request: Request):
    _require_admin(request)
    return {"entries": admin_audit_rows()}


@app.get("/api/conditions")
def conditions(participant_code: str):
    """Return only the reflection cue needed for the participant's current assigned trial."""
    session = get_session(participant_code)
    if session is None:
        raise HTTPException(status_code=404, detail="Start a session before loading its condition cue.")
    current = get_current_trial(participant_code)
    if current is None:
        return {}
    condition = get_condition(current["condition_code"])
    return {
        current["condition_code"]: {
            "reflection_seconds": condition.reflection_seconds,
            "guided_reflection": condition.guided_reflection,
        }
    }


@app.get("/api/model/status")
async def model_status():
    """Check local generation configuration without generating participant content."""
    if settings.generator == "mock":
        return {
            "provider": "mock",
            "ready_for_synthetic_testing": True,
            "ready_for_research": False,
            "message": "Mock output is for synthetic development tests only.",
        }
    if settings.generator == "ollama":
        configured = settings.ollama_model.strip()
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                response = await client.get(
                    settings.ollama_base_url.rstrip("/") + "/api/tags"
                )
                response.raise_for_status()
            installed = [
                item.get("name") or item.get("model")
                for item in response.json().get("models", [])
                if item.get("name") or item.get("model")
            ]
            matched = bool(configured) and any(
                name == configured
                or (":" not in configured and name.startswith(configured + ":"))
                for name in installed
            )
            return {
                "provider": "ollama",
                "ollama_reachable": True,
                "configured_model": configured or None,
                "installed_models": installed,
                "configured_model_installed": matched,
                "ready_for_synthetic_testing": matched,
                "ready_for_research": False,
                "message": (
                    "Model is installed; run the synthetic prompt-fidelity checks before study use."
                    if matched
                    else "Select an exact installed model name from ollama list and configure OLLAMA_MODEL."
                ),
            }
        except Exception:
            return {
                "provider": "ollama",
                "ollama_reachable": False,
                "configured_model": configured or None,
                "installed_models": [],
                "ready_for_synthetic_testing": False,
                "ready_for_research": False,
                "message": "Ollama is not reachable at the configured URL. Start Ollama and check OLLAMA_BASE_URL.",
            }
    return {
        "provider": settings.generator,
        "configured_model": settings.llm_model or None,
        "ready_for_synthetic_testing": bool(
            settings.llm_base_url and settings.llm_model
        ),
        "ready_for_research": False,
        "message": "A compatible runtime is configured, but it must be tested before any study use.",
    }


def _participant_session_view(session: dict) -> dict:
    """Return session progress without disclosing future task/condition assignments."""
    view = dict(session)
    next_index = int(session["next_index"])
    complete = bool(session["complete"])
    public_schedule = []
    for position, trial in enumerate(session["schedule"]):
        if complete or position < next_index:
            public_schedule.append(dict(trial))
        elif position == next_index:
            public_schedule.append(dict(trial))
        else:
            public_schedule.append({"position": position, "item_id": None, "condition_code": None})
    view["schedule"] = public_schedule
    return view


@app.post("/api/session/start")
def start_session(req: StartSessionRequest):
    session, created = get_or_create_session(req.participant_code)
    if created or not session_has_started(req.participant_code):
        log_event(
            req.participant_code,
            "SESSION",
            "SESSION",
            "session_started",
            {
                "sequence_index": session["sequence_index"],
                "item_rotation": session["item_rotation"],
                "schedule": session["schedule"],
                "schedule_version": "williams-5-v1",
                "researcher_prepared": not created,
            },
        )
    else:
        log_event(
            req.participant_code,
            "SESSION",
            "SESSION",
            "session_resumed",
            {"next_index": session["next_index"], "complete": session["complete"]},
        )
    return _participant_session_view(session)


@app.get("/api/session/{participant_code}")
def read_session(participant_code: str):
    session = get_session(participant_code)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return _participant_session_view(session)


@app.get("/api/session/{participant_code}/responses")
def read_session_responses(participant_code: str):
    if get_session(participant_code) is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return {"responses": get_session_responses(participant_code)}


@app.post("/api/event")
def api_event(req: EventRequest):
    # Every trial event must match the server-owned schedule. The participant
    # cannot change condition/item by editing browser fields or API requests.
    if req.condition == "SESSION" or req.item_id == "SESSION":
        raise HTTPException(
            status_code=400, detail="Session-level records use dedicated endpoints."
        )
    try:
        get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    expected = get_current_trial(req.participant_code)
    if expected is None:
        raise HTTPException(status_code=409, detail="No active assigned trial.")
    if (
        expected["condition_code"] != req.condition
        or expected["item_id"] != req.item_id
    ):
        raise HTTPException(
            status_code=409, detail="Event does not match the current assigned trial."
        )
    log_event(
        req.participant_code, req.condition, req.item_id, req.event_type, req.payload
    )
    return {"saved": True}


@app.post("/api/generate")
async def api_generate(req: GenerateRequest):
    speculative = req.speculative
    generation_id = req.generation_id
    scope = _generation_scope(req)
    task = asyncio.current_task()
    if speculative:
        _prune_generation_state()
        if not generation_id:
            raise HTTPException(
                status_code=400,
                detail="Speculative generation requires a generation_id.",
            )
        if generation_id in _CANCELLED_GENERATIONS:
            raise HTTPException(
                status_code=409, detail="Speculative generation was cancelled."
            )
        if (
            generation_id in _ACTIVE_GENERATIONS
            or generation_id in _PENDING_GENERATIONS
        ):
            raise HTTPException(
                status_code=409, detail="generation_id is already in use."
            )
        _ACTIVE_GENERATIONS[generation_id] = {
            "task": task,
            "scope": scope,
            "created_at": time.monotonic(),
        }
    try:
        condition = get_condition(req.condition)
        expected = get_current_trial(req.participant_code)
        if expected is None:
            raise HTTPException(
                status_code=409, detail="No active trial. Start or resume a session."
            )
        if (
            expected["condition_code"] != req.condition
            or expected["item_id"] != req.item_id
        ):
            raise HTTPException(
                status_code=409,
                detail="Condition/item do not match the assigned session trial.",
            )
        prompt = build_prompt(req, condition)
        prompt_digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        start = time.perf_counter()
        rationales, meta = await generate(req, condition)
        elapsed = int((time.perf_counter() - start) * 1000)
        event_payload = {
            "rating": req.rating,
            "rationales": rationales,
            "generation_ms": elapsed,
            "generator": meta,
            "item_text": req.item_text,
            "context_supplied_to_prompt": condition.rich_context
            and bool(req.task_context),
            "behavior_notes_supplied_to_prompt": condition.behavior_notes
            and bool(req.behavior_notes),
            "behavior_notes_text_to_model": req.behavior_notes
            if condition.behavior_notes
            else None,
            "self_input_to_model": req.self_input,
            "generation_id": req.generation_id,
            "prompt_template_version": "user-effects-0.6",
            "prompt_sha256": prompt_digest,
        }
        result = {"rationales": rationales, "generation_ms": elapsed, "generator": meta}
        if speculative:
            _PENDING_GENERATIONS[generation_id] = {
                "scope": scope,
                "event_payload": event_payload,
                "result": result,
                "created_at": time.monotonic(),
            }
            result["generation_id"] = generation_id
            return result
        log_event(
            req.participant_code,
            req.condition,
            req.item_id,
            "generation",
            event_payload,
        )
        return result
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Generation failed; check server logs and configuration.",
        ) from exc
    finally:
        if speculative and generation_id:
            active = _ACTIVE_GENERATIONS.get(generation_id)
            if active is not None and active.get("task") is task:
                _ACTIVE_GENERATIONS.pop(generation_id, None)


@app.post("/api/generate/cancel")
async def api_cancel_generation(req: GenerationControlRequest):
    _prune_generation_state()
    scope = _generation_scope(req)
    generation_id = req.generation_id
    active = _ACTIVE_GENERATIONS.get(generation_id)
    pending = _PENDING_GENERATIONS.get(generation_id)
    for entry in (active, pending):
        if entry is not None and not _scope_matches(entry["scope"], scope):
            raise HTTPException(
                status_code=409,
                detail="Generation does not match this participant/trial.",
            )
    # Tombstone covers cancellation racing ahead of the generation request.
    _CANCELLED_GENERATIONS[generation_id] = {
        "scope": scope,
        "created_at": time.monotonic(),
    }
    if pending is not None:
        _PENDING_GENERATIONS.pop(generation_id, None)
    cancelled_active = active is not None
    if active is not None:
        active_task = active.get("task")
        if active_task is not None and active_task is not asyncio.current_task():
            active_task.cancel()
    return {
        "cancelled": bool(cancelled_active or pending is not None),
        "in_flight": cancelled_active,
        "pending_result_discarded": pending is not None,
    }


@app.post("/api/generate/commit")
async def api_commit_generation(req: GenerationControlRequest):
    _prune_generation_state()
    generation_id = req.generation_id
    scope = _generation_scope(req)
    pending = _PENDING_GENERATIONS.get(generation_id)
    if pending is None:
        raise HTTPException(
            status_code=409,
            detail="No pending speculative result is available to commit.",
        )
    if not _scope_matches(pending["scope"], scope):
        raise HTTPException(
            status_code=409, detail="Generation does not match this participant/trial."
        )
    expected = get_current_trial(req.participant_code)
    if (
        expected is None
        or expected["condition_code"] != req.condition
        or expected["item_id"] != req.item_id
    ):
        raise HTTPException(
            status_code=409,
            detail="Condition/item do not match the assigned session trial.",
        )
    _PENDING_GENERATIONS.pop(generation_id, None)
    log_event(
        req.participant_code,
        req.condition,
        req.item_id,
        "generation",
        pending["event_payload"],
    )
    return {"committed": True, **pending["result"]}


@app.post("/api/response")
def api_response(req: SaveResponseRequest):
    try:
        get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    payload = req.model_dump()
    selected = payload["selected_rationales"]
    pre_display_text = payload["pre_display_text"].strip()
    final_text = payload["final_text"].strip()
    payload["rationale_participation"] = bool(final_text or selected)
    payload["final_text_present"] = bool(final_text)
    payload["self_input_before_suggestions_present"] = bool(pre_display_text)
    payload["selected_suggestion_count"] = len(selected)
    payload["not_selected_suggestion_count"] = len(payload["not_selected_rationales"])
    payload["participation_category"] = (
        "both"
        if final_text and selected
        else "self_text_only"
        if final_text
        else "suggestions_only"
        if selected
        else "none"
    )
    try:
        session = save_session_response(
            req.participant_code, req.condition, req.item_id, payload
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return {
        "saved": True,
        "derived": {
            "rationale_participation": payload["rationale_participation"],
            "participation_category": payload["participation_category"],
            "final_text_present": payload["final_text_present"],
            "selected_suggestion_count": payload["selected_suggestion_count"],
        },
        "session": _participant_session_view(session),
    }


@app.post("/api/response/revise")
def revise_response(req: SaveResponseRequest):
    """Save a participant correction as an auditable revision; admin APIs do not use this route."""
    try:
        condition = get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    payload = req.model_dump()
    selected = payload["selected_rationales"]
    final_text = payload["final_text"].strip()
    payload["rationale_participation"] = bool(final_text or selected)
    payload["final_text_present"] = bool(final_text)
    payload["self_input_before_suggestions_present"] = bool(
        payload["pre_display_text"].strip()
    )
    payload["selected_suggestion_count"] = len(selected)
    payload["not_selected_suggestion_count"] = len(payload["not_selected_rationales"])
    payload["participation_category"] = (
        "both"
        if final_text and selected
        else "self_text_only"
        if final_text
        else "suggestions_only"
        if selected
        else "none"
    )
    try:
        session, revision_number, supersedes_event_id, revised_payload = (
            revise_session_response(
                req.participant_code, req.condition, req.item_id, payload
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {
        "saved": True,
        "revised": True,
        "revision_number": revision_number,
        "supersedes_event_id": supersedes_event_id,
        "derived": {
            "rationale_participation": revised_payload["rationale_participation"],
            "participation_category": revised_payload["participation_category"],
            "final_text_present": revised_payload["final_text_present"],
            "selected_suggestion_count": revised_payload["selected_suggestion_count"],
        },
        "session": _participant_session_view(session),
    }


@app.post("/api/session/feedback")
def session_feedback(req: SessionFeedbackRequest):
    session = get_session(req.participant_code)
    if session is None or not session["complete"]:
        raise HTTPException(
            status_code=409,
            detail="Session must be complete before submitting final feedback.",
        )
    log_event(
        req.participant_code, "SESSION", "SESSION", "session_feedback", req.answers
    )
    return {"saved": True}


@app.get("/researcher/export.json")
def export_json(request: Request):
    """Download an authenticated JSON snapshot of research events and registry codes."""
    _require_admin(request)
    from .storage import admin_registered_participants

    return JSONResponse(
        content={
            "schema_version": 1,
            "events": export_rows(),
            "sessions": admin_session_backup_rows(),
            "registered_participants": admin_registered_participants(),
            "note": "Contains pseudonymous participant responses. Store securely and keep this file out of Git.",
        },
        headers={"Content-Disposition": 'attachment; filename="study_backup.json"'},
    )


@app.get("/researcher/export.csv")
def export_csv(request: Request):
    # Event exports can contain participant text and prompt snapshots. Require
    # the same explicit admin authentication as the researcher dashboard.
    _require_admin(request)
    rows = export_rows()
    output = io.StringIO()
    columns = [
        "event_id",
        "timestamp_utc",
        "participant_code",
        "condition_code",
        "item_id",
        "event_type",
        "payload_json",
    ]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=study_events.csv"},
    )
