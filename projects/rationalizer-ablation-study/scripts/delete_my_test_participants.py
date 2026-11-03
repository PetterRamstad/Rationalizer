#!/usr/bin/env python3
"""One-time deletion of the five explicitly named local test participants.

Run from the project root with: python scripts/delete_my_test_participants.py
The script creates a SQLite backup, previews matching participant rows, asks for
confirmation, deletes only exact participant codes, verifies, then removes itself.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

TARGET_CODES = {f"petter_test_{i:02d}" for i in range(1, 6)}
PROJECT_DIR = Path(__file__).resolve().parents[1]


def db_path() -> Path:
    configured = os.getenv("RATIONALIZER_DB", "data/study.sqlite3")
    path = Path(configured)
    if not path.is_absolute():
        path = PROJECT_DIR / path
    return path.resolve()


def find_participant_table(conn: sqlite3.Connection):
    """Find a table with participant_code or code column and target rows."""
    matches = []
    for (table,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'"): 
        columns = [row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')]
        code_col = next((c for c in ("participant_code", "code") if c in columns), None)
        if code_col:
            placeholders = ",".join("?" for _ in TARGET_CODES)
            rows = conn.execute(
                f'SELECT rowid, "{code_col}" FROM "{table}" WHERE "{code_col}" IN ({placeholders})',
                tuple(sorted(TARGET_CODES)),
            ).fetchall()
            if rows:
                matches.append((table, code_col, rows))
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one participant table containing target codes; found {len(matches)}: {[m[0] for m in matches]}")
    return matches[0]


def main() -> int:
    path = db_path()
    if not path.is_file():
        print(f"Database not found: {path}\nSet RATIONALIZER_DB or run from the project setup.")
        return 2
    backup = Path.home() / f"rationalizer-before-test-cleanup-{datetime.now():%Y%m%d-%H%M%S}.sqlite3"
    shutil.copy2(path, backup)
    try:
        backup.chmod(0o600)
    except OSError:
        pass
    print(f"Backup created: {backup}")

    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        check = conn.execute("PRAGMA quick_check").fetchone()
        if not check or check[0] != "ok":
            raise RuntimeError(f"Database integrity check failed: {check}")
        table, code_col, rows = find_participant_table(conn)
        print("Found these exact test participants:")
        for _, code in rows:
            print(f"  {code}")
        found = {code for _, code in rows}
        missing = TARGET_CODES - found
        if missing:
            print("Not found (already deleted or absent): " + ", ".join(sorted(missing)))
        if not rows:
            print("No matching participants. Nothing to delete.")
            return 0
        answer = input(f"Delete {len(rows)} participant row(s) from {table}? Type DELETE TEST DATA: ")
        if answer != "DELETE TEST DATA":
            print("Cancelled. No records deleted.")
            return 1
        conn.execute("BEGIN IMMEDIATE")
        placeholders = ",".join("?" for _ in found)
        conn.execute(f'DELETE FROM "{table}" WHERE "{code_col}" IN ({placeholders})', tuple(sorted(found)))
        conn.commit()
        remaining = conn.execute(f'SELECT COUNT(*) FROM "{table}" WHERE "{code_col}" IN ({placeholders})', tuple(sorted(found))).fetchone()[0]
        if remaining:
            raise RuntimeError(f"Verification failed: {remaining} target rows remain")
        print("Deleted and verified the selected participant rows.")
        print("Related rows are deleted only if the database defines cascading foreign keys.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    # Self-delete only after successful verification or an explicit no-op.
    try:
        Path(__file__).unlink()
        print("One-time cleanup script removed itself.")
    except OSError as exc:
        print(f"Could not remove script automatically: {exc}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Cleanup stopped safely: {exc}", file=sys.stderr)
        raise SystemExit(2)
