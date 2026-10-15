import asyncio
import csv
import hashlib
import io
import time
from pathlib import Path

import httpx

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .conditions import CONDITIONS, get_condition
from .config import settings
from .generator import build_prompt, generate
from .schemas import (
    EventRequest,
    GenerateRequest,
    GenerationControlRequest,
    SaveResponseRequest,
    SessionFeedbackRequest,
    StartSessionRequest,
)
from .storage import (
    export_rows,
    get_current_trial,
    get_or_create_session,
    get_session,
    log_event,
    save_session_response,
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
    return {"participant_code": value.participant_code, "condition": value.condition, "item_id": value.item_id}


def _scope_matches(left: dict, right: dict) -> bool:
    return all(left.get(key) == right.get(key) for key in ("participant_code", "condition", "item_id"))


def _prune_generation_state() -> None:
    cutoff = time.monotonic() - _GENERATION_STATE_TTL_SECONDS
    for collection in (_PENDING_GENERATIONS, _CANCELLED_GENERATIONS):
        for generation_id, entry in list(collection.items()):
            if entry.get("created_at", 0) < cutoff:
                collection.pop(generation_id, None)


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC / "index.html").read_text(encoding="utf-8")


@app.get("/api/conditions")
def conditions():
    return {
        code: {
            "name": condition.name,
            "rich_context": condition.rich_context,
            "behavior_notes": condition.behavior_notes,
            "prioritize_self_input": condition.prioritize_self_input,
            "reflection_seconds": condition.reflection_seconds,
            "guided_reflection": condition.guided_reflection,
        }
        for code, condition in CONDITIONS.items()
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
                response = await client.get(settings.ollama_base_url.rstrip("/") + "/api/tags")
                response.raise_for_status()
            installed = [
                item.get("name") or item.get("model")
                for item in response.json().get("models", [])
                if item.get("name") or item.get("model")
            ]
            matched = bool(configured) and any(
                name == configured or (":" not in configured and name.startswith(configured + ":"))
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
                    if matched else "Select an exact installed model name from ollama list and configure OLLAMA_MODEL."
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
        "ready_for_synthetic_testing": bool(settings.llm_base_url and settings.llm_model),
        "ready_for_research": False,
        "message": "A compatible runtime is configured, but it must be tested before any study use.",
    }


@app.post("/api/session/start")
def start_session(req: StartSessionRequest):
    session, created = get_or_create_session(req.participant_code)
    if created:
        log_event(
            req.participant_code, "SESSION", "SESSION", "session_started",
            {
                "sequence_index": session["sequence_index"],
                "item_rotation": session["item_rotation"],
                "schedule": session["schedule"],
                "schedule_version": "williams-5-v1",
            },
        )
    else:
        log_event(
            req.participant_code, "SESSION", "SESSION", "session_resumed",
            {"next_index": session["next_index"], "complete": session["complete"]},
        )
    return session


@app.get("/api/session/{participant_code}")
def read_session(participant_code: str):
    session = get_session(participant_code)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return session


@app.post("/api/event")
def api_event(req: EventRequest):
    # Every trial event must match the server-owned schedule. The participant
    # cannot change condition/item by editing browser fields or API requests.
    if req.condition == "SESSION" or req.item_id == "SESSION":
        raise HTTPException(status_code=400, detail="Session-level records use dedicated endpoints.")
    try:
        get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    expected = get_current_trial(req.participant_code)
    if expected is None:
        raise HTTPException(status_code=409, detail="No active assigned trial.")
    if expected["condition_code"] != req.condition or expected["item_id"] != req.item_id:
        raise HTTPException(status_code=409, detail="Event does not match the current assigned trial.")
    log_event(req.participant_code, req.condition, req.item_id, req.event_type, req.payload)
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
            raise HTTPException(status_code=400, detail="Speculative generation requires a generation_id.")
        if generation_id in _CANCELLED_GENERATIONS:
            raise HTTPException(status_code=409, detail="Speculative generation was cancelled.")
        if generation_id in _ACTIVE_GENERATIONS or generation_id in _PENDING_GENERATIONS:
            raise HTTPException(status_code=409, detail="generation_id is already in use.")
        _ACTIVE_GENERATIONS[generation_id] = {"task": task, "scope": scope, "created_at": time.monotonic()}
    try:
        condition = get_condition(req.condition)
        expected = get_current_trial(req.participant_code)
        if expected is None:
            raise HTTPException(status_code=409, detail="No active trial. Start or resume a session.")
        if expected["condition_code"] != req.condition or expected["item_id"] != req.item_id:
            raise HTTPException(status_code=409, detail="Condition/item do not match the assigned session trial.")
        prompt = build_prompt(req, condition)
        prompt_digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        start = time.perf_counter()
        rationales, meta = await generate(req, condition)
        elapsed = int((time.perf_counter() - start) * 1000)
        event_payload = {
            "rating": req.rating, "rationales": rationales, "generation_ms": elapsed, "generator": meta,
            "item_text": req.item_text,
            "context_supplied_to_prompt": condition.rich_context and bool(req.task_context),
            "behavior_notes_supplied_to_prompt": condition.behavior_notes and bool(req.behavior_notes),
            "behavior_notes_text_to_model": req.behavior_notes if condition.behavior_notes else None,
            "self_input_to_model": req.self_input,
            "prompt_template_version": "user-effects-0.5", "prompt_sha256": prompt_digest,
        }
        result = {"rationales": rationales, "generation_ms": elapsed, "generator": meta}
        if speculative:
            _PENDING_GENERATIONS[generation_id] = {
                "scope": scope, "event_payload": event_payload, "result": result, "created_at": time.monotonic()
            }
            result["generation_id"] = generation_id
            return result
        log_event(req.participant_code, req.condition, req.item_id, "generation", event_payload)
        return result
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Generation failed; check server logs and configuration.") from exc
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
            raise HTTPException(status_code=409, detail="Generation does not match this participant/trial.")
    # Tombstone covers cancellation racing ahead of the generation request.
    _CANCELLED_GENERATIONS[generation_id] = {"scope": scope, "created_at": time.monotonic()}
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
        raise HTTPException(status_code=409, detail="No pending speculative result is available to commit.")
    if not _scope_matches(pending["scope"], scope):
        raise HTTPException(status_code=409, detail="Generation does not match this participant/trial.")
    expected = get_current_trial(req.participant_code)
    if expected is None or expected["condition_code"] != req.condition or expected["item_id"] != req.item_id:
        raise HTTPException(status_code=409, detail="Condition/item do not match the assigned session trial.")
    _PENDING_GENERATIONS.pop(generation_id, None)
    log_event(req.participant_code, req.condition, req.item_id, "generation", pending["event_payload"])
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
        "both" if final_text and selected else
        "self_text_only" if final_text else
        "suggestions_only" if selected else
        "none"
    )
    try:
        session = save_session_response(req.participant_code, req.condition, req.item_id, payload)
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
        "session": session,
    }


@app.post("/api/session/feedback")
def session_feedback(req: SessionFeedbackRequest):
    session = get_session(req.participant_code)
    if session is None or not session["complete"]:
        raise HTTPException(status_code=409, detail="Session must be complete before submitting final feedback.")
    log_event(req.participant_code, "SESSION", "SESSION", "session_feedback", req.answers)
    return {"saved": True}


@app.get("/researcher/export.csv")
def export_csv():
    # Prototype endpoint has no authentication: keep bound to localhost only.
    rows = export_rows()
    output = io.StringIO()
    columns = [
        "event_id", "timestamp_utc", "participant_code", "condition_code",
        "item_id", "event_type", "payload_json",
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
