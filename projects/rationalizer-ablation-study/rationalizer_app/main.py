import csv
import hashlib
import io
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .conditions import CONDITIONS, get_condition
from .generator import build_prompt, generate
from .schemas import EventRequest, GenerateRequest, SaveResponseRequest
from .storage import export_rows, log_event

app = FastAPI(title="Rationalizer Ablation Study Prototype")
STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC / "index.html").read_text(encoding="utf-8")


@app.get("/api/conditions")
def conditions():
    return {
        code: {
            "name": condition.name,
            "reflection_seconds": condition.reflection_seconds,
            "rich_context": condition.rich_context,
            "behavior_notes": condition.behavior_notes,
            "prioritize_self_input": condition.prioritize_self_input,
        }
        for code, condition in CONDITIONS.items()
    }


@app.post("/api/event")
def api_event(req: EventRequest):
    try:
        get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_event(req.participant_code, req.condition, req.item_id, req.event_type, req.payload)
    return {"saved": True}


@app.post("/api/generate")
async def api_generate(req: GenerateRequest):
    try:
        condition = get_condition(req.condition)
        prompt = build_prompt(req, condition)
        prompt_digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
        start = time.perf_counter()
        rationales, meta = await generate(req, condition)
        elapsed = int((time.perf_counter() - start) * 1000)
        log_event(
            req.participant_code,
            req.condition,
            req.item_id,
            "generation",
            {
                "rating": req.rating,
                "rationales": rationales,
                "generation_ms": elapsed,
                "generator": meta,
                "item_text": req.item_text,
                "context_supplied_to_prompt": condition.rich_context and bool(req.task_context),
                "behavior_notes_supplied_to_prompt": condition.behavior_notes and bool(req.behavior_notes),
                "behavior_notes_text_to_model": req.behavior_notes if condition.behavior_notes else None,
                "self_input_to_model": req.self_input,
                "prompt_template_version": "user-effects-0.4",
                "prompt_sha256": prompt_digest,
            },
        )
        return {
            "rationales": rationales,
            "reflection_seconds": condition.reflection_seconds,
            "generation_ms": elapsed,
            "generator": meta,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Generation failed; check server logs and configuration.",
        ) from exc


@app.post("/api/response")
def api_response(req: SaveResponseRequest):
    try:
        get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    payload = req.model_dump()
    selected = payload["selected_rationales"]
    final_text = payload["final_text"].strip()
    payload["rationale_participation"] = bool(final_text or selected)
    payload["final_text_present"] = bool(final_text)
    payload["self_input_before_suggestions_present"] = bool(payload["pre_display_text"].strip())
    payload["selected_suggestion_count"] = len(selected)
    payload["not_selected_suggestion_count"] = len(payload["not_selected_rationales"])
    log_event(req.participant_code, req.condition, req.item_id, "response", payload)

    return {
        "saved": True,
        "derived": {
            "rationale_participation": payload["rationale_participation"],
            "final_text_present": payload["final_text_present"],
            "selected_suggestion_count": payload["selected_suggestion_count"],
        },
    }


@app.get("/researcher/export.csv")
def export_csv():
    # Prototype endpoint has no authentication: keep localhost-only.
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
