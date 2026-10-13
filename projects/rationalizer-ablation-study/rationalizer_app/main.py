import csv
import io
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from .conditions import CONDITIONS, get_condition
from .generator import generate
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
        start = time.perf_counter()
        rationales, meta = await generate(req, condition)
        elapsed = int((time.perf_counter() - start) * 1000)
        log_event(req.participant_code, req.condition, req.item_id, "generation", {
            "rating": req.rating, "rationales": rationales, "generation_ms": elapsed,
            "generator": meta, "item_text": req.item_text, "task_context": req.task_context,
            "behavior_notes_in_request": bool(req.behavior_notes), "self_input": req.self_input,
            "prompt_template_version": "0.3",
        })
        return {"rationales": rationales, "reflection_seconds": condition.reflection_seconds,
                "generation_ms": elapsed, "generator": meta}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Generation failed; check server logs and configuration.") from exc


@app.post("/api/response")
def api_response(req: SaveResponseRequest):
    try:
        get_condition(req.condition)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_event(req.participant_code, req.condition, req.item_id, "response", req.model_dump())
    return {"saved": True}


@app.get("/researcher/export.csv")
def export_csv():
    # Prototype endpoint has no authentication: keep localhost-only.
    rows = export_rows()
    output = io.StringIO()
    columns = ["event_id", "timestamp_utc", "participant_code", "condition_code", "item_id", "event_type", "payload_json"]
    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=study_events.csv"})
