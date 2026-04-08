from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.ad.ldap_client import get_ldap_client
from app.ad.ou import build_ou_tree, list_ous
from app.core.auth import CurrentUser, require_permission
from app.core.config import settings
from app.core.response import ApiResponse, ok

router = APIRouter(prefix="/api/ad/ou", tags=["ad-ou"])


@router.get("/tree", response_model=ApiResponse[list[dict]])
def get_ou_tree(
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.read"))],
):
    if not settings.ad_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AD 未配置")
    try:
        client = get_ldap_client()
        ous = list_ous(client)
        return ok(build_ou_tree(ous))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AD 连接失败")

