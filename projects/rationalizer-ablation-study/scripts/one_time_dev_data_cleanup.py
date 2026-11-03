#!/usr/bin/env python3
"""One-time, guarded cleanup of explicitly marked development participants.

Run from the rationalizer-ablation-study directory:
    python scripts/one_time_dev_data_cleanup.py

This script never removes the SQLite database itself. It backs up the database
outside the repository, deletes only rows belonging to participant codes with
the project's explicit test prefixes, verifies the result, and removes this
script only after a successful cleanup. Review the listed codes before
confirming. Do not use this utility after real participant collection begins.
"""

from __future__ import annotations

import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = Path(__file__).resolve()
EXPECTED_RELATIVE_DB = Path("data") / "study.sqlite3"
TEST_PREFIXES = ("SYNTHETIC-", "SYNTH-", "TEST-", "DEMO-")
REQUIRED_COLUMNS = {
    "events": {"event_id", "participant_code"},
    "sessions": {"participant_code"},
    "participant_registry": {"participant_code"},
    "admin_audit": {"target_participant_code"},
}


class CleanupError(RuntimeError):
    """Raised when any cleanup safeguard fails."""


def fail(message: str) -> None:
    raise CleanupError(message)


def resolve_database() -> Path:
    """Resolve configured SQLite path, but only within this project's data folder.

    Shell RATIONALIZER_DB takes precedence over .env, matching app configuration.
    Absolute paths and paths escaping data/ are rejected. Symlinks are rejected.
    """
    configured = os.environ.get("RATIONALIZER_DB")
    source = "process environment"

    if not configured:
        for env_file in (PROJECT_ROOT / ".env", PROJECT_ROOT / ".env.example"):
            if not env_file.is_file():
                continue
            for line in env_file.read_text(encoding="utf-8").splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#") or "=" not in stripped:
                    continue
                key, value = stripped.split("=", 1)
                if key.strip() == "RATIONALIZER_DB":
                    configured = value.strip().strip(chr(34) + chr(39)).strip()
                    source = env_file.name
                    break
            if configured:
                break

    configured = configured or str(EXPECTED_RELATIVE_DB).replace("\\", "/")
    candidate = Path(configured)
    if candidate.is_absolute():
        fail(f"{source} sets an absolute database path. Refusing to use it.")

    normalized = Path(os.path.normpath(str(candidate)))
    if normalized.parts[:1] != ("data",) or ".." in normalized.parts:
        fail(
            f"{source} database path must be inside the project's data/ folder; "
            "no changes were made."
        )

    data_dir = PROJECT_ROOT / "data"
    db_path = PROJECT_ROOT / normalized
    if data_dir.is_symlink() or db_path.is_symlink():
        fail("The data directory or database is a symbolic link. Refusing to proceed.")
    if not data_dir.is_dir() or not db_path.is_file():
        fail(f"Configured database not found: {db_path}")
    if db_path.resolve().parent != data_dir.resolve() and data_dir.resolve() not in db_path.resolve().parents:
        fail("Database resolves outside the expected data directory.")
    if db_path.resolve() == PROJECT_ROOT.resolve():
        fail("Database path resolves to the project root.")
    return db_path


def connect_readonly(db_path: Path) -> sqlite3.Connection:
    uri = db_path.as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def inspect_database(db_path: Path) -> tuple[set[str], list[str]]:
    with connect_readonly(db_path) as connection:
        integrity = connection.execute("PRAGMA quick_check").fetchone()[0]
        if integrity != "ok":
            fail(f"SQLite quick_check failed: {integrity}")

        table_rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        tables = {row[0] for row in table_rows}
        missing = set(REQUIRED_COLUMNS) - tables
        if missing:
            fail(f"Database schema is not recognized; missing tables: {sorted(missing)}")

        for table, required in REQUIRED_COLUMNS.items():
            actual = {
                row["name"]
                for row in connection.execute(f"PRAGMA table_info({table})").fetchall()
            }
            if not required.issubset(actual):
                fail(f"Unexpected schema for {table}; required columns are missing.")

        codes: set[str] = set()
        queries = (
            "SELECT participant_code AS code FROM events",
            "SELECT participant_code AS code FROM sessions",
            "SELECT participant_code AS code FROM participant_registry",
            "SELECT target_participant_code AS code FROM admin_audit",
        )
        for query in queries:
            codes.update(
                row["code"]
                for row in connection.execute(query).fetchall()
                if isinstance(row["code"], str)
            )

    marked = sorted(
        code for code in codes if code.upper().startswith(TEST_PREFIXES)
    )
    return tables, marked


def make_backup(db_path: Path) -> Path:
    """Use SQLite's backup API so committed WAL content is included."""
    backup_root = Path.home() / "rationalizer-study-backups"
    backup_root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if backup_root.is_symlink():
        fail("Backup directory is a symbolic link.")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = backup_root / f"study-before-dev-cleanup-{timestamp}.sqlite3"
    if backup_path.exists():
        fail(f"Backup already exists; refusing to overwrite: {backup_path}")

    source = sqlite3.connect(db_path, timeout=10)
    destination = sqlite3.connect(backup_path)
    try:
        source.backup(destination)
        result = destination.execute("PRAGMA quick_check").fetchone()[0]
        if result != "ok":
            fail(f"Backup integrity check failed: {result}")
    except Exception:
        destination.close()
        source.close()
        backup_path.unlink(missing_ok=True)
        raise
    finally:
        try:
            destination.close()
        except Exception:
            pass
        try:
            source.close()
        except Exception:
            pass
    try:
        backup_path.chmod(0o600)
    except OSError:
        fail("Could not restrict backup file permissions; cleanup aborted.")
    return backup_path


def remove_test_rows(db_path: Path, marked_codes: list[str]) -> dict[str, int]:
    """Delete only records directly associated with the explicitly marked codes."""
    counts: dict[str, int] = {}
    connection = sqlite3.connect(db_path, timeout=10)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")
        placeholders = ",".join("?" for _ in marked_codes)
        parameters = tuple(marked_codes)

        statements = (
            ("events", f"DELETE FROM events WHERE participant_code IN ({placeholders})"),
            ("sessions", f"DELETE FROM sessions WHERE participant_code IN ({placeholders})"),
            (
                "participant_registry",
                f"DELETE FROM participant_registry WHERE participant_code IN ({placeholders})",
            ),
            (
                "admin_audit",
                f"DELETE FROM admin_audit WHERE target_participant_code IN ({placeholders})",
            ),
        )
        for table, statement in statements:
            cursor = connection.execute(statement, parameters)
            counts[table] = cursor.rowcount

        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    return counts


def verify_cleanup(db_path: Path, deleted_codes: list[str]) -> None:
    with connect_readonly(db_path) as connection:
        integrity = connection.execute("PRAGMA quick_check").fetchone()[0]
        if integrity != "ok":
            fail(f"Post-cleanup SQLite quick_check failed: {integrity}")
        remaining: set[str] = set()
        queries = (
            "SELECT participant_code AS code FROM events",
            "SELECT participant_code AS code FROM sessions",
            "SELECT participant_code AS code FROM participant_registry",
            "SELECT target_participant_code AS code FROM admin_audit",
        )
        for query in queries:
            remaining.update(
                row["code"]
                for row in connection.execute(query).fetchall()
                if isinstance(row["code"], str)
            )
    leftovers = [
        code for code in deleted_codes
        if code in remaining and code.upper().startswith(TEST_PREFIXES)
    ]
    if leftovers:
        fail(f"Verification found remaining records for: {leftovers}")


def main() -> int:
    if not PROJECT_ROOT.is_dir() or SCRIPT_PATH.parent != PROJECT_ROOT / "scripts":
        fail("Script is not running from the expected project scripts directory.")

    db_path = resolve_database()
    _tables, marked_codes = inspect_database(db_path)

    if not marked_codes:
        print("No explicitly marked development/test participant codes were found.")
        print("No database changes were made. Script retained for review.")
        return 0

    print("\nThe following participant codes are explicitly marked as test data:")
    for code in marked_codes:
        print(f"  - {code}")
    print(
        "\nOnly rows tied to these codes will be deleted from events, sessions, "
        "participant_registry, and admin_audit."
    )
    print("The SQLite database file and all other repository files will be retained.")
    expected = f"CLEAN-TEST-DATA:{db_path.name}"
    typed = input(f"\nType exactly '{expected}' to continue: ").strip()
    if typed != expected:
        print("Confirmation did not match. No changes were made.")
        return 1

    backup_path = make_backup(db_path)
    print(f"Verified backup created outside repository: {backup_path}")

    counts = remove_test_rows(db_path, marked_codes)
    verify_cleanup(db_path, marked_codes)

    print("\nCleanup verified. Deleted row counts:")
    for table, count in counts.items():
        print(f"  {table}: {count}")
    print("No unmarked participant codes or non-database project files were targeted.")

    # Self-remove only after the backup, transaction, and verification succeed.
    try:
        SCRIPT_PATH.unlink()
    except OSError as exc:
        print(
            f"WARNING: cleanup succeeded, but the script could not delete itself: {exc}",
            file=sys.stderr,
        )
        return 2
    print("One-time cleanup script deleted itself.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except CleanupError as exc:
        print(f"SAFETY STOP: {exc}", file=sys.stderr)
        raise SystemExit(2)
    except KeyboardInterrupt:
        print("\nInterrupted. No further actions will be taken.", file=sys.stderr)
        raise SystemExit(130)
