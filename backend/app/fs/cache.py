from __future__ import annotations

from datetime import datetime
from typing import Any

from app.db.sqlserver import execute, query


def list_cached_permissions(share_path: str) -> list[dict[str, Any]]:
    sql = """
SELECT SharePath, IdentityName, Rights, AccessType, IsInherited, InheritanceFlags, PropagationFlags, UpdatedAt
FROM Cache_FilePermission
WHERE SharePath = ?
ORDER BY IdentityName
"""
    return query(sql, (share_path,))


def replace_cached_permissions(share_path: str, rows: list[dict[str, Any]]) -> None:
    execute("DELETE FROM Cache_FilePermission WHERE SharePath = ?", (share_path,))
    if not rows:
        return
    now = datetime.utcnow()
    insert_sql = """
INSERT INTO Cache_FilePermission
(SharePath, IdentityName, Rights, AccessType, IsInherited, InheritanceFlags, PropagationFlags, UpdatedAt)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""
    for r in rows:
        execute(
            insert_sql,
            (
                share_path,
                str(r["IdentityName"]),
                str(r["Rights"]),
                str(r["AccessType"]),
                1 if bool(r.get("IsInherited")) else 0,
                r.get("InheritanceFlags"),
                r.get("PropagationFlags"),
                now,
            ),
        )

