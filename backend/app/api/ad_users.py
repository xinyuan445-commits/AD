from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.ad.ldap_client import get_ldap_client
from app.ad.users import create_user_ldaps, list_users, reset_password_ldaps, set_enabled
from app.api.schemas import AdUserOut, CreateAdUserIn, DnBody, PageResult, ResetPasswordIn
from app.audit.service import write_audit_log
from app.core.config import settings
from app.core.auth import CurrentUser, require_permission
from app.core.response import ApiResponse, ok

router = APIRouter(prefix="/api/ad/users", tags=["ad-users"])

def _audit(**kwargs) -> None:
    try:
        write_audit_log(**kwargs)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="审计写入失败")


@router.get("", response_model=ApiResponse[PageResult[AdUserOut]])
def api_list_ad_users(
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.read"))],
    keyword: str | None = Query(default=None),
    current: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=200),
):
    if not settings.ad_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AD 未配置")
    try:
        client = get_ldap_client()
        users, total = list_users(client, keyword=keyword, current=current, page_size=pageSize)
        return ok(PageResult[AdUserOut](items=[AdUserOut(**u.__dict__) for u in users], total=total))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AD 连接失败")


@router.post("", response_model=ApiResponse[dict])
def api_create_ad_user(
    body: CreateAdUserIn,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    target = f"sAMAccountName={body.sAMAccountName}"
    _audit(
        operator=user.username,
        action="ad.user.create",
        target=target,
        before_state=None,
        after_state={"sAMAccountName": body.sAMAccountName, "displayName": body.displayName, "ouDn": body.ouDn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        dn = create_user_ldaps(
            client,
            sAMAccountName=body.sAMAccountName,
            displayName=body.displayName,
            password=body.password,
            ou_dn=body.ouDn,
        )
        _audit(
            operator=user.username,
            action="ad.user.create",
            target=dn,
            before_state=None,
            after_state={"dn": dn, "sAMAccountName": body.sAMAccountName, "displayName": body.displayName},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.user.create",
            target=target,
            before_state=None,
            after_state={"sAMAccountName": body.sAMAccountName, "displayName": body.displayName},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="创建失败")


@router.post("/disable", response_model=ApiResponse[dict])
def api_disable_ad_user(
    body: DnBody,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    _audit(
        operator=user.username,
        action="ad.user.disable",
        target=body.dn,
        before_state=None,
        after_state={"dn": body.dn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        set_enabled(client, dn=body.dn, enabled=False)
        _audit(
            operator=user.username,
            action="ad.user.disable",
            target=body.dn,
            before_state=None,
            after_state={"dn": body.dn},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.user.disable",
            target=body.dn,
            before_state=None,
            after_state={"dn": body.dn},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="禁用失败")


@router.post("/enable", response_model=ApiResponse[dict])
def api_enable_ad_user(
    body: DnBody,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    _audit(
        operator=user.username,
        action="ad.user.enable",
        target=body.dn,
        before_state=None,
        after_state={"dn": body.dn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        set_enabled(client, dn=body.dn, enabled=True)
        _audit(
            operator=user.username,
            action="ad.user.enable",
            target=body.dn,
            before_state=None,
            after_state={"dn": body.dn},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.user.enable",
            target=body.dn,
            before_state=None,
            after_state={"dn": body.dn},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="启用失败")


@router.post("/reset-password", response_model=ApiResponse[dict])
def api_reset_password(
    body: ResetPasswordIn,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    _audit(
        operator=user.username,
        action="ad.user.reset_password",
        target=body.dn,
        before_state=None,
        after_state={"dn": body.dn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        reset_password_ldaps(client, dn=body.dn, new_password=body.newPassword)
        _audit(
            operator=user.username,
            action="ad.user.reset_password",
            target=body.dn,
            before_state=None,
            after_state={"dn": body.dn},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.user.reset_password",
            target=body.dn,
            before_state=None,
            after_state={"dn": body.dn},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="重置失败")

