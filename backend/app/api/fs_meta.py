from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.config import settings
from app.core.auth import CurrentUser, require_permission
from app.core.response import ApiResponse, ok

router = APIRouter(prefix="/api/fs/meta", tags=["fs-meta"])


@router.get("", response_model=ApiResponse[dict])
def fs_meta(
    _user: Annotated[CurrentUser, Depends(require_permission("fs.permission.read"))],
):
    allowed = [r.strip() for r in settings.fs_allowed_roots.split(";") if r.strip()]
    sync_roots = [r.strip() for r in settings.fs_sync_roots.split(";") if r.strip()]
    return ok(
        {
            "allowedRoots": allowed,
            "syncRoots": sync_roots,
            "syncMaxDepth": settings.fs_sync_max_depth,
            "syncMaxPaths": settings.fs_sync_max_paths,
            "aclBackupDir": settings.fs_acl_backup_dir,
        }
    )
