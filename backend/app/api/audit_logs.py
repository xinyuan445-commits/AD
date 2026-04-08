from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.schemas import AuditLogOut, PageResult
from app.core.auth import CurrentUser, require_permission
from app.core.response import ApiResponse, ok
from app.db.sqlserver import query

router = APIRouter(prefix="/api/audit/logs", tags=["audit-logs"])


def _dt_to_str(v: Any) -> str:
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    return str(v)


@router.get("", response_model=ApiResponse[PageResult[AuditLogOut]])
def list_audit_logs(
    user: Annotated[CurrentUser, Depends(require_permission("audit.read"))],
    keyword: str | None = Query(default=None),
    operator: str | None = Query(default=None),
    action: str | None = Query(default=None),
    success: bool | None = Query(default=None),
    current: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=200),
):
    where = ["1=1"]
    params: list[Any] = []
    if keyword:
        where.append("(Operator LIKE ? OR Action LIKE ? OR Target LIKE ? OR Message LIKE ?)")
        kw = f"%{keyword}%"
        params.extend([kw, kw, kw, kw])
    if operator:
        where.append("Operator = ?")
        params.append(operator)
    if action:
        where.append("Action = ?")
        params.append(action)
    if success is not None:
        where.append("Success = ?")
        params.append(1 if success else 0)

    where_sql = " AND ".join(where)

    try:
        total_rows = query(f"SELECT COUNT(1) AS Cnt FROM Sys_AuditLog WHERE {where_sql}", tuple(params))
        total = int(total_rows[0]["Cnt"]) if total_rows else 0

        offset = (current - 1) * pageSize
        items_rows = query(
            f"""
SELECT Id, Operator, Action, Target, BeforeState, AfterState, Success, Message, CreatedAt
FROM Sys_AuditLog
WHERE {where_sql}
ORDER BY CreatedAt DESC, Id DESC
OFFSET ? ROWS FETCH NEXT ? ROWS ONLY
""",
            tuple([*params, offset, pageSize]),
        )
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

    items: list[AuditLogOut] = []
    for r in items_rows:
        items.append(
            AuditLogOut(
                id=int(r["Id"]),
                operator=str(r["Operator"]),
                action=str(r["Action"]),
                target=str(r["Target"]),
                beforeState=r.get("BeforeState"),
                afterState=r.get("AfterState"),
                success=bool(r["Success"]),
                message=str(r["Message"]),
                createdAt=_dt_to_str(r["CreatedAt"]),
            )
        )

    return ok(PageResult[AuditLogOut](items=items, total=total))

