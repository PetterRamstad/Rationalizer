#!/usr/bin/env python3
"""One-time cleanup of the user's explicitly named local test participants.

Run from projects/rationalizer-ablation-study:
    python scripts/delete_my_test_participants.py

Backs up the configured SQLite database, previews exact matching codes, asks for
confirmation, deletes matching rows from events and sessions, verifies, then
self-deletes. No other participant codes are targeted.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import sys
from dotenv import load_dotenv
from datetime import datetime
from pathlib import Path

TARGET_CODES = {f"petter_test_{i:02d}" for i in range(1, 6)}
PROJECT_DIR = Path(__file__).resolve().parents[1]


def resolve_db_path() -> Path:
    # Match app configuration while honoring an existing shell variable.
    env_file = PROJECT_DIR / ".env"
    example_file = PROJECT_DIR / ".env.example"
    if env_file.is_file():
        load_dotenv(env_file, override=False)
    elif example_file.is_file():
        load_dotenv(example_file, override=False)

    configured_db = os.environ.get("RATIONALIZER_DB")
    if not configured_db:
        configured_db = "data/study.sqlite3"
    database_path = Path(configured_db)
    if not database_path.is_absolute():
        database_path = PROJECT_DIR / database_path
    return database_path.resolve()


def main() -> int:
    db = resolve_db_path()
    if not db.is_file():
        print(f"Database not found: {db}", file=sys.stderr)
        print("Check RATIONALIZER_DB and your local project configuration.")
        return 2

    backup = Path.home() / (
        f"rationalizer-before-test-cleanup-{datetime.now():%Y%m%d-%H%M%S}.sqlite3"
    )
    shutil.copy2(db, backup)
    try:
        backup.chmod(0o600)
    except OSError:
        pass
    print(f"Backup created: {backup}")

    conn = sqlite3.connect(db, timeout=10)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        integrity = conn.execute("PRAGMA quick_check").fetchone()
        if not integrity or integrity[0] != "ok":
            raise RuntimeError(f"SQLite integrity check failed: {integrity}")

        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        required = {"sessions", "events"}
        missing_tables = required - tables
        if missing_tables:
            raise RuntimeError(
                f"Expected Rationalizer tables missing: {sorted(missing_tables)}"
            )

        session_codes = {
            row[0]
            for row in conn.execute(
                "SELECT participant_code FROM sessions WHERE participant_code IN "
                f"({','.join('?' for _ in TARGET_CODES)})",
                tuple(sorted(TARGET_CODES)),
            )
        }
        event_codes = {
            row[0]
            for row in conn.execute(
                "SELECT DISTINCT participant_code FROM events WHERE participant_code IN "
                f"({','.join('?' for _ in TARGET_CODES)})",
                tuple(sorted(TARGET_CODES)),
            )
        }
        found = session_codes | event_codes
        print("Exact test participant codes found:")
        for code in sorted(found):
            print(f"  {code}")
        absent = TARGET_CODES - found
        if absent:
            print("Not present: " + ", ".join(sorted(absent)))
        if not found:
            print("No matching test participants found. Nothing to delete.")
            return 0

        counts = {}
        for table in ("events", "sessions"):
            placeholders = ",".join("?" for _ in found)
            counts[table] = conn.execute(
                f"SELECT COUNT(*) FROM {table} WHERE participant_code IN ({placeholders})",
                tuple(sorted(found)),
            ).fetchone()[0]
        print(f"Rows to delete: events={counts['events']}, sessions={counts['sessions']}")
        confirmation = input(
            "Type DELETE TEST DATA to remove only these five named test accounts: "
        )
        if confirmation != "DELETE TEST DATA":
            print("Cancelled. No records deleted.")
            return 1

        placeholders = ",".join("?" for _ in found)
        values = tuple(sorted(found))
        conn.execute("BEGIN IMMEDIATE")
        # events first; these tables use participant_code directly, not a participant table.
        conn.execute(
            f"DELETE FROM events WHERE participant_code IN ({placeholders})", values
        )
        conn.execute(
            f"DELETE FROM sessions WHERE participant_code IN ({placeholders})", values
        )
        conn.commit()

        remaining_events = conn.execute(
            f"SELECT COUNT(*) FROM events WHERE participant_code IN ({placeholders})",
            values,
        ).fetchone()[0]
        remaining_sessions = conn.execute(
            f"SELECT COUNT(*) FROM sessions WHERE participant_code IN ({placeholders})",
            values,
        ).fetchone()[0]
        if remaining_events or remaining_sessions:
            raise RuntimeError(
                f"Verification failed: events={remaining_events}, sessions={remaining_sessions}"
            )
        print("Deleted and verified the matching events and sessions.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    try:
        Path(__file__).unlink()
        print("Cleanup script deleted itself.")
    except OSError as exc:
        print(f"Cleanup succeeded, but script could not self-delete: {exc}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Cleanup stopped safely: {exc}", file=sys.stderr)
        raise SystemExit(2)
