import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from .config import settings
from .scheduling import (
    ITEM_IDS,
    WILLIAMS_SEQUENCES,
    build_schedule,
    choose_least_used_index,
)


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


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
    conn.execute(
        """CREATE TABLE IF NOT EXISTS participant_registry (
            participant_code TEXT PRIMARY KEY,
            registered_utc TEXT NOT NULL,
            registered_by TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS admin_audit (
            audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp_utc TEXT NOT NULL,
            admin_username TEXT NOT NULL,
            target_participant_code TEXT NOT NULL,
            action TEXT NOT NULL,
            payload_json TEXT NOT NULL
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
        row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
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
        row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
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
                (
                    participant_code,
                    sequence_index,
                    item_rotation,
                    json.dumps(schedule),
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
            ).fetchone()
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
        (
            _utc_now(),
            participant_code,
            condition,
            item_id,
            event_type,
            json.dumps(payload, ensure_ascii=False),
        ),
    )


def log_event(participant_code, condition, item_id, event_type, payload):
    conn = connect()
    try:
        _insert_event(conn, participant_code, condition, item_id, event_type, payload)
        conn.commit()
    finally:
        conn.close()


def save_session_response(
    participant_code: str, condition: str, item_id: str, payload: dict
):
    """Save a response and advance its session atomically after validating the assigned trial."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
        session = _session_from_row(row)
        if session is None:
            raise ValueError("Start a session before submitting an item response.")
        if session["complete"]:
            raise ValueError("This session is already complete.")
        expected = session["schedule"][session["next_index"]]
        if expected["condition_code"] != condition or expected["item_id"] != item_id:
            raise ValueError(
                "This response does not match the current assigned condition and item."
            )
        if int(payload.get("trial_position", -1)) != int(expected["position"]):
            raise ValueError(
                "Response trial position does not match the current assigned session position."
            )
        _insert_event(conn, participant_code, condition, item_id, "response", payload)
        next_index = session["next_index"] + 1
        conn.execute(
            "UPDATE sessions SET next_index = ?, updated_utc = ? WHERE participant_code = ?",
            (next_index, _utc_now(), participant_code),
        )
        row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
        conn.commit()
        return _session_from_row(row)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_session_responses(participant_code: str):
    """Return the latest saved response or participant revision for each assigned task."""
    conn = connect()
    try:
        event_rows = [
            dict(row)
            for row in conn.execute(
                """SELECT * FROM events
                WHERE participant_code = ? AND event_type IN ('response', 'response_revision', 'generation')
                ORDER BY event_id""",
                (participant_code,),
            ).fetchall()
        ]
        for row in event_rows:
            try:
                row["payload"] = json.loads(row["payload_json"])
            except (TypeError, json.JSONDecodeError):
                row["payload"] = {}
        latest_responses = _latest_response_rows(event_rows)
        results = []
        for response in latest_responses:
            candidate_events = [
                row
                for row in event_rows
                if row["event_type"] == "generation"
                and row["condition_code"] == response["condition_code"]
                and row["item_id"] == response["item_id"]
            ]
            response["candidate_rationales"] = (
                candidate_events[-1]["payload"].get("rationales", [])
                if candidate_events
                else []
            )
            results.append(
                {
                    "event_id": response["event_id"],
                    "timestamp_utc": response["timestamp_utc"],
                    "condition_code": response["condition_code"],
                    "item_id": response["item_id"],
                    "event_type": response["event_type"],
                    "payload": response["payload"],
                }
            )
        return results
    finally:
        conn.close()


def revise_session_response(
    participant_code: str, condition: str, item_id: str, payload: dict
):
    """Record a participant correction as a new event without altering task history or session progress."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        session_row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
        session = _session_from_row(session_row)
        if session is None:
            raise ValueError("Start a session before revising a response.")
        position = int(payload.get("trial_position", -1))
        if position < 0 or position >= session["next_index"]:
            raise ValueError("Only already-saved trials can be revised.")
        expected = session["schedule"][position]
        if expected["condition_code"] != condition or expected["item_id"] != item_id:
            raise ValueError(
                "Revision does not match the participant's assigned trial at this position."
            )
        existing_rows = conn.execute(
            """SELECT * FROM events
            WHERE participant_code = ? AND condition_code = ? AND item_id = ?
            AND event_type IN ('response', 'response_revision')
            ORDER BY event_id""",
            (participant_code, condition, item_id),
        ).fetchall()
        if not existing_rows:
            raise ValueError("There is no saved response to revise for this trial.")
        previous = dict(existing_rows[-1])
        previous_payload = json.loads(previous["payload_json"])
        immutable_fields = (
            "participant_code",
            "condition",
            "item_id",
            "item_text",
            "self_input_to_model",
            "time_to_first_character_ms",
            "reflection_wait_ms",
            "generation_ms",
            "elapsed_ms",
            "task_actions",
            "task_duration_ms",
            "trial_position",
        )
        revised = dict(payload)
        for field in immutable_fields:
            if field in previous_payload:
                revised[field] = previous_payload[field]
        final_text = str(revised.get("final_text", "") or "").strip()
        selected = revised.get("selected_rationales") or []
        not_selected = revised.get("not_selected_rationales") or []
        revised["rationale_participation"] = bool(final_text or selected)
        revised["final_text_present"] = bool(final_text)
        revised["self_input_before_suggestions_present"] = bool(
            str(revised.get("pre_display_text", "") or "").strip()
        )
        revised["selected_suggestion_count"] = len(selected)
        revised["not_selected_suggestion_count"] = len(not_selected)
        revised["participation_category"] = (
            "both"
            if final_text and selected
            else "self_text_only"
            if final_text
            else "suggestions_only"
            if selected
            else "none"
        )
        existing_revision_numbers = [
            int(json.loads(row["payload_json"]).get("revision_number", 0))
            for row in existing_rows
            if row["event_type"] == "response_revision"
        ]
        revision_number = max(existing_revision_numbers, default=0) + 1
        revised["revision_number"] = revision_number
        revised["supersedes_event_id"] = int(previous["event_id"])
        revised["rating_before_revision"] = previous_payload.get("rating")
        revised["changed_fields"] = [
            field
            for field in (
                "rating",
                "pre_display_text",
                "final_text",
                "selected_rationales",
                "not_selected_rationales",
                "outcome_ratings",
            )
            if previous_payload.get(field) != revised.get(field)
        ]
        revised["revision_note"] = (
            "Participant corrected their saved response; original event retained."
        )
        _insert_event(
            conn, participant_code, condition, item_id, "response_revision", revised
        )
        row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
        conn.commit()
        return (
            _session_from_row(row),
            revision_number,
            int(previous["event_id"]),
            revised,
        )
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def export_rows():
    conn = connect()
    try:
        return [
            dict(row)
            for row in conn.execute("SELECT * FROM events ORDER BY event_id").fetchall()
        ]
    finally:
        conn.close()


TEST_PARTICIPANT_PREFIXES = ("SYNTHETIC-", "SYNTH-", "TEST-", "DEMO-")


def is_test_participant_code(participant_code: str) -> bool:
    """Return whether a participant code explicitly marks a synthetic test account."""
    return isinstance(participant_code, str) and participant_code.upper().startswith(
        TEST_PARTICIPANT_PREFIXES
    )


def _latest_response_rows(events):
    """Return the latest response or revision for each assigned trial."""
    latest = {}
    for row in events:
        if row["event_type"] not in ("response", "response_revision"):
            continue
        key = (row["participant_code"], row["condition_code"], row["item_id"])
        latest[key] = row
    return list(latest.values())


def get_session_responses(participant_code: str):
    """Return the latest saved response or revision for each assigned task."""
    conn = connect()
    try:
        event_rows = [
            dict(row)
            for row in conn.execute(
                """SELECT * FROM events
                WHERE participant_code = ? AND event_type IN ('response', 'response_revision', 'generation')
                ORDER BY event_id""",
                (participant_code,),
            ).fetchall()
        ]
        for row in event_rows:
            try:
                row["payload"] = json.loads(row["payload_json"])
            except (TypeError, json.JSONDecodeError):
                row["payload"] = {}
        latest_responses = _latest_response_rows(event_rows)
        results = []
        for response in latest_responses:
            generation_rows = [
                row
                for row in event_rows
                if row["event_type"] == "generation"
                and row["condition_code"] == response["condition_code"]
                and row["item_id"] == response["item_id"]
            ]
            results.append(
                {
                    "event_id": response["event_id"],
                    "timestamp_utc": response["timestamp_utc"],
                    "condition_code": response["condition_code"],
                    "item_id": response["item_id"],
                    "event_type": response["event_type"],
                    "payload": response["payload"],
                    "candidate_rationales": generation_rows[-1]["payload"].get(
                        "rationales", []
                    )
                    if generation_rows
                    else [],
                }
            )
        return results
    finally:
        conn.close()


def admin_list_participants():
    """Read-only participant overview for an authenticated admin."""
    conn = connect()
    try:
        sessions = {
            row["participant_code"]: _session_from_row(row)
            for row in conn.execute("SELECT * FROM sessions").fetchall()
        }
        events = [
            dict(row)
            for row in conn.execute("SELECT * FROM events ORDER BY event_id").fetchall()
        ]
        registry = {
            row["participant_code"]: dict(row)
            for row in conn.execute("SELECT * FROM participant_registry").fetchall()
        }
        codes = set(sessions)
        codes.update(row["participant_code"] for row in events)
        codes.update(registry)
        latest_responses = _latest_response_rows(events)
        summaries = {}
        for row in events:
            summary = summaries.setdefault(
                row["participant_code"],
                {
                    "event_count": 0,
                    "last_activity": None,
                    "task_completion_keys": set(),
                    "session_started": False,
                    "session_prepared": False,
                },
            )
            summary["event_count"] += 1
            if (
                summary["last_activity"] is None
                or row["timestamp_utc"] > summary["last_activity"]
            ):
                summary["last_activity"] = row["timestamp_utc"]
            if row["event_type"] == "task_completed":
                summary["task_completion_keys"].add(
                    (row["condition_code"], row["item_id"])
                )
            if row["event_type"] == "session_started":
                summary["session_started"] = True
            if row["event_type"] == "session_prepared":
                summary["session_prepared"] = True
        response_counts = {}
        for row in latest_responses:
            response_counts[row["participant_code"]] = (
                response_counts.get(row["participant_code"], 0) + 1
            )

        participants = []
        for code in codes:
            session = sessions.get(code)
            summary = summaries.get(
                code,
                {
                    "event_count": 0,
                    "last_activity": None,
                    "task_completion_keys": set(),
                    "session_started": False,
                    "session_prepared": False,
                },
            )
            progress = session["next_index"] if session else 0
            registration = registry.get(code)
            if session and session["complete"]:
                status = "complete"
            elif session and summary["session_prepared"] and not summary["session_started"]:
                status = "allocated"
            elif session:
                status = "in_progress"
            elif registration:
                status = "registered"
            else:
                status = "events_without_session"
            participants.append(
                {
                    "participant_code": code,
                    "is_test_account": is_test_participant_code(code),
                    "status": status,
                    "next_index": progress,
                    "progress_total": len(session["schedule"]) if session else 5,
                    "progress_percent": round(
                        100 * progress / max(1, len(session["schedule"]))
                    )
                    if session
                    else 0,
                    "responses_saved": response_counts.get(code, 0),
                    "task_completions": len(summary["task_completion_keys"]),
                    "event_count": summary["event_count"],
                    "last_activity": summary["last_activity"]
                    or (session["updated_utc"] if session else None),
                    "created_utc": session["created_utc"] if session else None,
                    "registered_utc": registration["registered_utc"] if registration else None,
                    "registered_by": registration["registered_by"] if registration else None,
                    "schedule": session["schedule"] if session else [],
                }
            )
        participants.sort(
            key=lambda item: (item["last_activity"] or "", item["participant_code"]),
            reverse=True,
        )
        return participants
    finally:
        conn.close()


def admin_participant_detail(participant_code: str):
    """Return read-only session, response and event detail for admin inspection."""
    conn = connect()
    try:
        session_row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?", (participant_code,)
        ).fetchone()
        session = _session_from_row(session_row)
        registry_row = conn.execute(
            "SELECT participant_code, registered_utc, registered_by FROM participant_registry WHERE participant_code = ?",
            (participant_code,),
        ).fetchone()
        registration = dict(registry_row) if registry_row else None
        event_rows = [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM events WHERE participant_code = ? ORDER BY event_id",
                (participant_code,),
            ).fetchall()
        ]
        if session is None and not event_rows and registration is None:
            return None
        for row in event_rows:
            try:
                row["payload"] = json.loads(row["payload_json"])
            except (TypeError, json.JSONDecodeError):
                row["payload"] = {}
        latest_responses = _latest_response_rows(event_rows)
        for response in latest_responses:
            gen_rows = [
                row
                for row in event_rows
                if row["condition_code"] == response["condition_code"]
                and row["item_id"] == response["item_id"]
                and row["event_type"] == "generation"
            ]
            response["candidate_rationales"] = (
                gen_rows[-1]["payload"].get("rationales", []) if gen_rows else []
            )
        return {
            "participant_code": participant_code,
            "is_test_account": is_test_participant_code(participant_code),
            "registration": registration,
            "session": session,
            "responses": sorted(latest_responses, key=lambda item: item["event_id"]),
            "events": event_rows,
        }
    finally:
        conn.close()


def reset_test_participant(participant_code: str, admin_username: str):
    """Delete one explicitly marked synthetic/test account, retaining a separate audit record."""
    if not is_test_participant_code(participant_code):
        raise ValueError(
            "Only clearly prefixed synthetic/test participant codes can be reset."
        )
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        event_count = int(
            conn.execute(
                "SELECT COUNT(*) FROM events WHERE participant_code = ?",
                (participant_code,),
            ).fetchone()[0]
        )
        session_exists = (
            conn.execute(
                "SELECT 1 FROM sessions WHERE participant_code = ?", (participant_code,)
            ).fetchone()
            is not None
        )
        conn.execute(
            "DELETE FROM events WHERE participant_code = ?", (participant_code,)
        )
        conn.execute(
            "DELETE FROM sessions WHERE participant_code = ?", (participant_code,)
        )
        payload = {
            "events_deleted": event_count,
            "session_deleted": session_exists,
            "restriction": "synthetic/test-prefixed participant codes only",
        }
        conn.execute(
            """INSERT INTO admin_audit
            (timestamp_utc, admin_username, target_participant_code, action, payload_json)
            VALUES (?, ?, ?, ?, ?)""",
            (
                _utc_now(),
                admin_username,
                participant_code,
                "reset_test_participant",
                json.dumps(payload),
            ),
        )
        conn.commit()
        return payload
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def admin_audit_rows(limit: int = 100):
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT * FROM admin_audit ORDER BY audit_id DESC LIMIT ?",
            (max(1, min(int(limit), 500)),),
        ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item.pop("payload_json"))
            result.append(item)
        return result
    finally:
        conn.close()



def admin_prepare_participant_session(participant_code: str, admin_username: str):
    """Allocate and lock the existing counterbalanced schedule for a registered code."""
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        registered = conn.execute(
            "SELECT 1 FROM participant_registry WHERE participant_code = ?",
            (participant_code,),
        ).fetchone()
        if registered is None:
            raise ValueError("Register this participant code before preparing a session.")

        row = conn.execute(
            "SELECT * FROM sessions WHERE participant_code = ?",
            (participant_code,),
        ).fetchone()
        created = row is None
        if created:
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
                (
                    participant_code,
                    sequence_index,
                    item_rotation,
                    json.dumps(schedule),
                    now,
                    now,
                ),
            )
            _insert_event(
                conn,
                participant_code,
                "SESSION",
                "SESSION",
                "session_prepared",
                {
                    "sequence_index": sequence_index,
                    "item_rotation": item_rotation,
                    "schedule_version": "williams-5-v1",
                    "prepared_by": admin_username,
                },
            )
            row = conn.execute(
                "SELECT * FROM sessions WHERE participant_code = ?",
                (participant_code,),
            ).fetchone()

        now = _utc_now()
        conn.execute(
            """INSERT INTO admin_audit
            (timestamp_utc, admin_username, target_participant_code, action, payload_json)
            VALUES (?, ?, ?, ?, ?)""",
            (
                now,
                admin_username,
                participant_code,
                "prepare_participant_session",
                json.dumps({"new_schedule_allocated": created}),
            ),
        )
        conn.commit()
        return _session_from_row(row), created
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def session_has_started(participant_code: str) -> bool:
    conn = connect()
    try:
        return conn.execute(
            "SELECT 1 FROM events WHERE participant_code = ? AND event_type = 'session_started' LIMIT 1",
            (participant_code,),
        ).fetchone() is not None
    finally:
        conn.close()



def admin_record_technical_issue(
    participant_code: str, category: str, admin_username: str
):
    """Record a predefined technical/interruption category without free-text notes."""
    allowed = {
        "browser_interruption",
        "participant_requested_break",
        "model_unavailable",
        "generation_error",
        "interface_error",
        "other",
    }
    if category not in allowed:
        raise ValueError("Unsupported technical issue category.")
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        session = conn.execute(
            "SELECT 1 FROM sessions WHERE participant_code = ?",
            (participant_code,),
        ).fetchone()
        if session is None:
            raise ValueError("A session must exist before recording a technical issue.")
        _insert_event(
            conn,
            participant_code,
            "SESSION",
            "SESSION",
            "researcher_technical_issue",
            {"category": category, "recorded_by": admin_username},
        )
        now = _utc_now()
        conn.execute(
            """INSERT INTO admin_audit
            (timestamp_utc, admin_username, target_participant_code, action, payload_json)
            VALUES (?, ?, ?, ?, ?)""",
            (
                now,
                admin_username,
                participant_code,
                "record_technical_issue",
                json.dumps({"category": category}),
            ),
        )
        conn.commit()
        return {"participant_code": participant_code, "category": category, "timestamp_utc": now}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Researcher registry and aggregate views. Registry records contain pseudonymous codes only.
def admin_register_participant(participant_code: str, admin_username: str):
    code = participant_code.strip()
    if not code or len(code) > 64 or not code.replace("-", "").replace("_", "").isalnum():
        raise ValueError("Participant code may contain only letters, numbers, hyphens and underscores.")
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        exists = conn.execute(
            "SELECT 1 FROM sessions WHERE participant_code = ? UNION SELECT 1 FROM events WHERE participant_code = ? LIMIT 1",
            (code, code),
        ).fetchone()
        registered = conn.execute(
            "SELECT 1 FROM participant_registry WHERE participant_code = ?", (code,)
        ).fetchone()
        if exists or registered:
            raise ValueError("This participant code is already registered or has an existing session.")
        now = _utc_now()
        conn.execute(
            "INSERT INTO participant_registry (participant_code, registered_utc, registered_by) VALUES (?, ?, ?)",
            (code, now, admin_username),
        )
        conn.execute(
            "INSERT INTO admin_audit (timestamp_utc, admin_username, target_participant_code, action, payload_json) VALUES (?, ?, ?, ?, ?)",
            (now, admin_username, code, "register_participant", json.dumps({"registry_only": True})),
        )
        conn.commit()
        return {"participant_code": code, "registered_utc": now, "status": "registered"}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def admin_session_backup_rows():
    """Return complete session schedules and progress for an authenticated backup."""
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT * FROM sessions ORDER BY participant_code"
        ).fetchall()
        return [_session_from_row(row) for row in rows]
    finally:
        conn.close()


def admin_registered_participants():
    conn = connect()
    try:
        return [dict(row) for row in conn.execute(
            "SELECT participant_code, registered_utc, registered_by FROM participant_registry ORDER BY registered_utc DESC"
        ).fetchall()]
    finally:
        conn.close()


def admin_condition_summary():
    """Summarize the latest saved response per participant and condition."""
    conn = connect()
    try:
        rows = conn.execute(
            """SELECT e.* FROM events e
            WHERE e.event_type IN ('response', 'response_revision')
            ORDER BY e.event_id"""
        ).fetchall()
        latest = {}
        for row in rows:
            payload = json.loads(row["payload_json"] or "{}")
            latest[(row["participant_code"], row["condition_code"], row["item_id"])] = payload
        codes = ("A0", "A1", "A2", "A3", "A4")
        patterns = ("self_text_only", "suggestions_only", "both", "none")
        summary = {code: {"condition_code": code, "n": 0, "participated": 0, "patterns": {p: 0 for p in patterns}, "ratings": {}, "experience": {}} for code in codes}
        task_summary = {
            item_id: {"item_id": item_id, "n": 0, "rating_sum": 0, "ratings": {}}
            for item_id in ITEM_IDS
        }
        for (_, condition, item_id), payload in latest.items():
            if item_id in task_summary:
                task_entry = task_summary[item_id]
                task_entry["n"] += 1
                task_rating = payload.get("rating")
                if isinstance(task_rating, int) and not isinstance(task_rating, bool) and 1 <= task_rating <= 7:
                    task_entry["rating_sum"] += task_rating
                    task_entry["ratings"][str(task_rating)] = task_entry["ratings"].get(str(task_rating), 0) + 1
            if condition not in summary:
                continue
            entry = summary[condition]
            entry["n"] += 1
            final_text = bool(str(payload.get("final_text") or "").strip())
            selected = bool(payload.get("selected_rationales") or [])
            participated = final_text or selected
            entry["participated"] += int(participated)
            pattern = ("both" if final_text and selected else "self_text_only" if final_text else "suggestions_only" if selected else "none")
            entry["patterns"][pattern] += 1
            rating = payload.get("rating")
            if isinstance(rating, int) and not isinstance(rating, bool) and 1 <= rating <= 7:
                entry["ratings"].setdefault(str(rating), 0)
                entry["ratings"][str(rating)] += 1
            for item, value in (payload.get("outcome_ratings") or {}).items():
                if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 7:
                    vals = entry["experience"].setdefault(item, [])
                    vals.append(value)
        result = []
        for code in codes:
            entry = summary[code]
            entry["participation_rate"] = round(entry["participated"] / entry["n"], 4) if entry["n"] else None
            entry["experience"] = {k: {"n": len(v), "mean": round(sum(v) / len(v), 3)} for k, v in entry["experience"].items()}
            result.append(entry)
        task_result = []
        for item_id in ITEM_IDS:
            entry = task_summary[item_id]
            entry["mean_rating"] = round(entry["rating_sum"] / entry["n"], 3) if entry["n"] else None
            entry.pop("rating_sum")
            task_result.append(entry)
        return {
            "conditions": result,
            "tasks": task_result,
            "responses_used": len(latest),
            "definition": "non-empty final_text OR at least one selected_rationales; latest response/revision per participant-condition-item",
        }
    finally:
        conn.close()
