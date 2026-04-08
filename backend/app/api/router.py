from __future__ import annotations

from fastapi import APIRouter

from app.api.ad_groups import router as ad_groups_router
from app.api.ad_ou import router as ad_ou_router
from app.api.ad_users import router as ad_users_router
from app.api.auth import router as auth_router
from app.api.audit_logs import router as audit_logs_router
from app.api.fs_meta import router as fs_meta_router
from app.api.fs_permissions import router as fs_permissions_router
from app.api.fs_sync import router as fs_sync_router
from app.api.meta import router as meta_router
from app.api.system import router as system_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(ad_users_router)
router.include_router(ad_ou_router)
router.include_router(ad_groups_router)
router.include_router(audit_logs_router)
router.include_router(meta_router)
router.include_router(fs_meta_router)
router.include_router(fs_permissions_router)
router.include_router(fs_sync_router)
router.include_router(system_router)

