from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from app.audit.service import write_audit_log
from app.core.auth import CurrentUser, require_permission
from app.core.response import ApiResponse, ok
from app.fs.full_sync import sync_configured_roots

router = APIRouter(prefix="/api/fs/sync", tags=["fs-sync"])


@router.post("/full", response_model=ApiResponse[dict])
def sync_full(
    background_tasks: BackgroundTasks,
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.sync"))],
):
    try:
        write_audit_log(
            operator=user.username,
            action="fs.permission.full_sync",
            target="fs_sync_roots",
            before_state=None,
            after_state=None,
            success=False,
            message="开始",
        )
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="审计写入失败")

    def _job() -> None:
        try:
            result = sync_configured_roots()
            write_audit_log(
                operator=user.username,
                action="fs.permission.full_sync",
                target="fs_sync_roots",
                before_state=None,
                after_state=result,
                success=True,
                message="成功",
            )
        except Exception as e:
            write_audit_log(
                operator=user.username,
                action="fs.permission.full_sync",
                target="fs_sync_roots",
                before_state=None,
                after_state=None,
                success=False,
                message=str(e),
            )

    background_tasks.add_task(_job)
    return ok({"queued": True})

