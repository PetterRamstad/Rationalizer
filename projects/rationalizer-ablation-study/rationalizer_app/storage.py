import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .config import settings


def connect():
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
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
    conn.commit()
    return conn


def log_event(participant_code, condition, item_id, event_type, payload):
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO events(timestamp_utc, participant_code, condition_code, item_id, event_type, payload_json) VALUES (?, ?, ?, ?, ?, ?)",
            (datetime.now(timezone.utc).isoformat(), participant_code, condition, item_id,
             event_type, json.dumps(payload, ensure_ascii=False)),
        )
        conn.commit()
    finally:
        conn.close()


def export_rows():
    conn = connect()
    try:
        return [dict(row) for row in conn.execute("SELECT * FROM events ORDER BY event_id").fetchall()]
    finally:
        conn.close()
