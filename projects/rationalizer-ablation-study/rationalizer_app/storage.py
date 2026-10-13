import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .config import settings
from .scheduling import CONDITION_CODES, ITEM_IDS, WILLIAMS_SEQUENCES, build_schedule, choose_least_used_index


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect():
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp_utc TEXT NOT NULL,
            participant_code TEXT NOT NULL,
            condition_code TEXT NOT NULL,
            item_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            payload_json TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS sessions (
            participant_code TEXT PRIMARY KEY,
            sequence_index INTEGER NOT NULL,
            item_rotation INTEGER NOT NULL,
            schedule_json TEXT NOT NULL,
            next_index INTEGER NOT NULL DEFAULT 0,
            created_utc TEXT NOT NULL,
            updated_utc TEXT NOT NULL
        )"""
    )
    conn.commit()
    return conn


def _session_from_row(row):
    if row is None:
        return None
    schedule = json.loads(row["schedule_json"])
    next_index = int(row["next_index"])
    return {
        "participant_code": row["participant_code"],
        "sequence_index": int(row["sequence_index"]),
        "item_rotation": int(row["item_rotation"]),
        "schedule": schedule,
        "next_index": next_index,
        "complete": next_index >= len(schedule),
        "created_utc": row["created_utc"],
        "updated_utc": row["updated_utc"],
    }


def get_session(participant_code: str):
    conn = connect()
    try:
        row = conn.execute("SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)).fetchone()
        return _session_from_row(row)
    finally:
        conn.close()


def get_current_trial(participant_code: str):
    session = get_session(participant_code)
    if session is None or session["complete"]:
        return None
    return session["schedule"][session["next_index"]]


def get_or_create_session(participant_code: str):
    """Allocate a stable session and a marginally balanced counterbalancing schedule."""
    conn = connect()
    created = False
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)).fetchone()
        if row is None:
            sequence_counts = {
                int(record["sequence_index"]): int(record["n"])
                for record in conn.execute(
                    "SELECT sequence_index, COUNT(*) AS n FROM sessions GROUP BY sequence_index"
                ).fetchall()
            }
            rotation_counts = {
                int(record["item_rotation"]): int(record["n"])
                for record in conn.execute(
                    "SELECT item_rotation, COUNT(*) AS n FROM sessions GROUP BY item_rotation"
                ).fetchall()
            }
            sequence_index = choose_least_used_index(
                sequence_counts, len(WILLIAMS_SEQUENCES), participant_code, "sequence"
            )
            item_rotation = choose_least_used_index(
                rotation_counts, len(ITEM_IDS), participant_code, "item-rotation"
            )
            schedule = build_schedule(sequence_index, item_rotation)
            now = _utc_now()
            conn.execute(
                """INSERT INTO sessions
                (participant_code, sequence_index, item_rotation, schedule_json, next_index, created_utc, updated_utc)
                VALUES (?, ?, ?, ?, 0, ?, ?)""",
                (participant_code, sequence_index, item_rotation, json.dumps(schedule), now, now),
            )
            row = conn.execute("SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)).fetchone()
            created = True
        conn.commit()
        return _session_from_row(row), created
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _insert_event(conn, participant_code, condition, item_id, event_type, payload):
    conn.execute(
        """INSERT INTO events
        (timestamp_utc, participant_code, condition_code, item_id, event_type, payload_json)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (_utc_now(), participant_code, condition, item_id, event_type, json.dumps(payload, ensure_ascii=False)),
    )


def log_event(participant_code, condition, item_id, event_type, payload):
    conn = connect()
    try:
        _insert_event(conn, participant_code, condition, item_id, event_type, payload)
        conn.commit()
    finally:
        conn.close()


def save_session_response(participant_code: str, condition: str, item_id: str, payload: dict):
    """Save a response and advance its session atomically after validating the assigned trial."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)).fetchone()
        session = _session_from_row(row)
        if session is None:
            raise ValueError("Start a session before submitting an item response.")
        if session["complete"]:
            raise ValueError("This session is already complete.")
        expected = session["schedule"][session["next_index"]]
        if expected["condition_code"] != condition or expected["item_id"] != item_id:
            raise ValueError("This response does not match the current assigned condition and item.")
        if int(payload.get("trial_position", -1)) != int(expected["position"]):
            raise ValueError("Response trial position does not match the current assigned session position.")
        _insert_event(conn, participant_code, condition, item_id, "response", payload)
        next_index = session["next_index"] + 1
        conn.execute(
            "UPDATE sessions SET next_index = ?, updated_utc = ? WHERE participant_code = ?",
            (next_index, _utc_now(), participant_code),
        )
        row = conn.execute("SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)).fetchone()
        conn.commit()
        return _session_from_row(row)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def export_rows():
    conn = connect()
    try:
        return [dict(row) for row in conn.execute("SELECT * FROM events ORDER BY event_id").fetchall()]
    finally:
        conn.close()
