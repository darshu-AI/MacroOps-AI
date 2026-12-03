"""SQLite-backed exception resolution log.

Creates and maintains a single new table `stage2_exception_resolution_log`
inside the existing analytical database (reports/data/analytics.sqlite). Stage
1 tables are never modified. All other tables remain read-only.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RESOLUTION_LOG_TABLE = "stage2_exception_resolution_log"
RESOLVABLE_STATUSES = ("OPEN", "ESCALATED", "RESOLVED", "DISMISSED")


@contextmanager
def _connect(db_path: Path) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection


def init_resolution_log(db_path: Path) -> None:
    """Create the resolution-log table if it does not already exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as connection:
        connection.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {RESOLUTION_LOG_TABLE} (
                exception_id TEXT PRIMARY KEY,
                rule TEXT NOT NULL,
                severity TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id TEXT NOT NULL,
                order_id TEXT,
                store_id TEXT,
                status TEXT NOT NULL DEFAULT 'OPEN',
                notes TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                resolved_at TEXT
            )
            """
        )
        connection.execute(
            f"CREATE INDEX IF NOT EXISTS idx_{RESOLUTION_LOG_TABLE}_status "
            f"ON {RESOLUTION_LOG_TABLE}(status)"
        )
        connection.execute(
            f"CREATE INDEX IF NOT EXISTS idx_{RESOLUTION_LOG_TABLE}_rule "
            f"ON {RESOLUTION_LOG_TABLE}(rule)"
        )
        # Relabel the original historical rule without creating fresh cases.
        legacy = connection.execute(
            f"SELECT 1 FROM {RESOLUTION_LOG_TABLE} WHERE rule = 'sla_at_risk' LIMIT 1"
        ).fetchone()
        if legacy:
            connection.execute(
                f"UPDATE {RESOLUTION_LOG_TABLE} SET rule = 'sla_near_miss' WHERE rule = 'sla_at_risk'"
            )


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def upsert_exceptions(
    db_path: Path, exceptions: list[dict[str, Any]]
) -> dict[str, int]:
    """Insert newly detected exceptions; existing rows are left untouched.

    Returns counts of inserted and already-present exception IDs.
    """
    init_resolution_log(db_path)
    now = _now_iso()
    with _connect(db_path) as connection:
        cursor = connection.executemany(
            f"""
            INSERT INTO {RESOLUTION_LOG_TABLE}
            (exception_id, rule, severity, entity_type, entity_id, order_id,
             store_id, status, created_at, updated_at)
            VALUES (:exception_id, :rule, :severity, :entity_type, :entity_id,
                    :order_id, :store_id, :status, :now, :now)
            ON CONFLICT(exception_id) DO NOTHING
            """,
            ({"order_id": None, "store_id": None, "status": "OPEN", **record, "now": now}
             for record in exceptions),
        )
        inserted = cursor.rowcount
    return {"inserted": inserted, "already_present": len(exceptions) - inserted}


def resolution_statuses(db_path: Path) -> dict[str, str]:
    with _connect(db_path) as connection:
        return dict(connection.execute(f"SELECT exception_id, status FROM {RESOLUTION_LOG_TABLE}"))


def update_status(
    db_path: Path,
    exception_id: str,
    status: str,
    notes: str | None = None,
) -> bool:
    """Transition one exception to a new resolution-log status."""
    if status not in RESOLVABLE_STATUSES:
        raise ValueError(f"Invalid status {status!r}; allowed: {RESOLVABLE_STATUSES}")
    init_resolution_log(db_path)
    now = _now_iso()
    resolved_at = now if status == "RESOLVED" else None
    with _connect(db_path) as connection:
        cursor = connection.execute(
            f"""
            UPDATE {RESOLUTION_LOG_TABLE}
            SET status = ?, updated_at = ?, resolved_at = ?,
                notes = COALESCE(?, notes)
            WHERE exception_id = ?
            """,
            (status, now, resolved_at, notes, exception_id),
        )
        return cursor.rowcount > 0


def list_exceptions(db_path: Path) -> list[dict[str, Any]]:
    """Return every resolution-log row ordered by severity rank then ID."""
    init_resolution_log(db_path)
    rank_case = "CASE severity WHEN 'critical' THEN 5 WHEN 'high' THEN 4 "
    rank_case += "WHEN 'medium' THEN 3 WHEN 'low' THEN 2 WHEN 'info' THEN 1 ELSE 0 END"
    with _connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            f"""
            SELECT exception_id, rule, severity, entity_type, entity_id, order_id,
                   store_id, status, notes, created_at, updated_at, resolved_at
            FROM {RESOLUTION_LOG_TABLE}
            ORDER BY {rank_case} DESC, exception_id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_exception(db_path: Path, exception_id: str) -> dict[str, Any] | None:
    init_resolution_log(db_path)
    with _connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            f"SELECT * FROM {RESOLUTION_LOG_TABLE} WHERE exception_id = ?",
            (exception_id,),
        ).fetchone()
    return dict(row) if row else None
