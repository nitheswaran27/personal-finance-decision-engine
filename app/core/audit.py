from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.models.plan import AuditRecord, PlanRequest, PlanResponse, ValidationIssue


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                request_json TEXT NOT NULL,
                response_json TEXT NOT NULL,
                issues_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_audit_record(
    db_path: Path,
    request: PlanRequest,
    response: PlanResponse,
    issues: list[ValidationIssue],
) -> int:
    created_at = datetime.now(timezone.utc).isoformat()
    request_json = json.dumps(request.model_dump(), sort_keys=True)
    response_json = json.dumps(response.model_dump(), sort_keys=True)
    issues_json = json.dumps([issue.model_dump() for issue in issues], sort_keys=True)
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO audit_records (created_at, request_json, response_json, issues_json)
            VALUES (?, ?, ?, ?)
            """,
            (created_at, request_json, response_json, issues_json),
        )
        conn.commit()
        return int(cursor.lastrowid)


def update_audit_response(db_path: Path, audit_id: int, response: PlanResponse) -> None:
    response_json = json.dumps(response.model_dump(), sort_keys=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE audit_records SET response_json = ? WHERE id = ?",
            (response_json, audit_id),
        )
        conn.commit()


def get_audit_record(db_path: Path, audit_id: int) -> AuditRecord | None:
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM audit_records WHERE id = ?",
            (audit_id,),
        ).fetchone()
    if row is None:
        return None
    request = PlanRequest.model_validate(json.loads(row["request_json"]))
    response = PlanResponse.model_validate(json.loads(row["response_json"]))
    issues = [
        ValidationIssue.model_validate(item)
        for item in json.loads(row["issues_json"])
    ]
    created_at = datetime.fromisoformat(row["created_at"])
    return AuditRecord(
        id=row["id"],
        created_at=created_at,
        request=request,
        response=response,
        issues=issues,
    )
