from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.ad.groups import add_member_ldaps, create_group_ldaps, list_groups, remove_member_ldaps
from app.ad.ldap_client import get_ldap_client
from app.api.schemas import AdGroupOut, CreateAdGroupIn, GroupMemberIn, PageResult
from app.audit.service import write_audit_log
from app.core.auth import CurrentUser, require_permission
from app.core.config import settings
from app.core.response import ApiResponse, ok

router = APIRouter(prefix="/api/ad/groups", tags=["ad-groups"])


def _audit(**kwargs) -> None:
    try:
        write_audit_log(**kwargs)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="审计写入失败")


@router.get("", response_model=ApiResponse[PageResult[AdGroupOut]])
def api_list_ad_groups(
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.read"))],
    keyword: str | None = Query(default=None),
    current: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=200),
):
    if not settings.ad_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AD 未配置")
    try:
        client = get_ldap_client()
        groups, total = list_groups(client, keyword=keyword, current=current, page_size=pageSize)
        items = [
            AdGroupOut(dn=g.dn, cn=g.cn, description=g.description, memberCount=g.member_count) for g in groups
        ]
        return ok(PageResult[AdGroupOut](items=items, total=total))
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="AD 连接失败")


@router.post("", response_model=ApiResponse[dict])
def api_create_ad_group(
    body: CreateAdGroupIn,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    target = f"cn={body.cn}"
    _audit(
        operator=user.username,
        action="ad.group.create",
        target=target,
        before_state=None,
        after_state={"cn": body.cn, "ouDn": body.ouDn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        dn = create_group_ldaps(client, cn=body.cn, description=body.description, ou_dn=body.ouDn)
        _audit(
            operator=user.username,
            action="ad.group.create",
            target=dn,
            before_state=None,
            after_state={"dn": dn, "cn": body.cn},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.group.create",
            target=target,
            before_state=None,
            after_state={"cn": body.cn},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="创建失败")


@router.post("/members/add", response_model=ApiResponse[dict])
def api_add_group_member(
    body: GroupMemberIn,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    _audit(
        operator=user.username,
        action="ad.group.add_member",
        target=body.groupDn,
        before_state=None,
        after_state={"groupDn": body.groupDn, "memberDn": body.memberDn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        add_member_ldaps(client, group_dn=body.groupDn, member_dn=body.memberDn)
        _audit(
            operator=user.username,
            action="ad.group.add_member",
            target=body.groupDn,
            before_state=None,
            after_state={"groupDn": body.groupDn, "memberDn": body.memberDn},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.group.add_member",
            target=body.groupDn,
            before_state=None,
            after_state={"groupDn": body.groupDn, "memberDn": body.memberDn},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="操作失败")


@router.post("/members/remove", response_model=ApiResponse[dict])
def api_remove_group_member(
    body: GroupMemberIn,
    user: Annotated[CurrentUser, Depends(require_permission("ad.user.write"))],
):
    _audit(
        operator=user.username,
        action="ad.group.remove_member",
        target=body.groupDn,
        before_state=None,
        after_state={"groupDn": body.groupDn, "memberDn": body.memberDn},
        success=False,
        message="开始",
    )
    try:
        client = get_ldap_client()
        remove_member_ldaps(client, group_dn=body.groupDn, member_dn=body.memberDn)
        _audit(
            operator=user.username,
            action="ad.group.remove_member",
            target=body.groupDn,
            before_state=None,
            after_state={"groupDn": body.groupDn, "memberDn": body.memberDn},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="ad.group.remove_member",
            target=body.groupDn,
            before_state=None,
            after_state={"groupDn": body.groupDn, "memberDn": body.memberDn},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="操作失败")

