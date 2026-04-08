from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from app.db.sqlserver import execute


def _to_json(v: dict[str, Any] | None) -> str | None:
    if v is None:
        return None
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def write_audit_log(
    *,
    operator: str,
    action: str,
    target: str,
    before_state: dict[str, Any] | None,
    after_state: dict[str, Any] | None,
    success: bool,
    message: str,
) -> None:
    sql = """
INSERT INTO Sys_AuditLog
(Operator, Action, Target, BeforeState, AfterState, Success, Message, CreatedAt)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""
    created_at = datetime.utcnow()
    try:
        execute(
            sql,
            (
                operator,
                action,
                target,
                _to_json(before_state),
                _to_json(after_state),
                1 if success else 0,
                message,
                created_at,
            ),
        )
    except Exception as e:
        raise RuntimeError("审计写入失败") from e

