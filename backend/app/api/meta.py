from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings
from app.core.response import ApiResponse, ok

router = APIRouter(prefix="/api/meta", tags=["meta"])


@router.get("/config", response_model=ApiResponse[dict])
def config_status():
    return ok(
        {
            "adConfigured": bool(settings.ad_password),
            "dbConfigured": bool(settings.db_password),
            "fsConfigured": bool(settings.fs_allowed_roots.strip()),
        }
    )

