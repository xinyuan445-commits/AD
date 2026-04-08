from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status

from app.api.schemas import FsBatchSetPermissionIn, FsPermissionOut, FsRemovePermissionIn, FsSetPermissionIn
from app.audit.service import write_audit_log
from app.core.auth import CurrentUser, require_permission
from app.core.response import ApiResponse, ok
from app.fs.cache import list_cached_permissions
from app.fs.icacls import backup_acl, deny, disable_inheritance_copy, grant, remove
from app.fs.path_policy import is_allowed_path
from app.fs.sync import read_acl, sync_one_path

router = APIRouter(prefix="/api/fs/permissions", tags=["fs-permissions"])


def _audit(**kwargs) -> None:
    try:
        write_audit_log(**kwargs)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="审计写入失败")


def _inherit_flags(mode: str) -> str:
    m = mode.strip().lower()
    if m == "folder":
        return "(CI)"
    if m == "file":
        return "(OI)"
    if m == "this":
        return ""
    raise ValueError("inheritMode 不合法")


@router.get("", response_model=ApiResponse[list[FsPermissionOut]])
def get_cached_permissions(
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.read"))],
    sharePath: str = Query(min_length=1),
):
    if not is_allowed_path(sharePath):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="路径不允许")
    rows = list_cached_permissions(sharePath)
    items: list[FsPermissionOut] = []
    for r in rows:
        items.append(
            FsPermissionOut(
                sharePath=str(r["SharePath"]),
                identityName=str(r["IdentityName"]),
                rights=str(r["Rights"]),
                accessType=str(r["AccessType"]),
                isInherited=bool(r["IsInherited"]),
                inheritanceFlags=r.get("InheritanceFlags"),
                propagationFlags=r.get("PropagationFlags"),
                updatedAt=str(r["UpdatedAt"]) if r.get("UpdatedAt") is not None else None,
            )
        )
    return ok(items)


@router.get("/live", response_model=ApiResponse[list[FsPermissionOut]])
def get_live_permissions(
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.read"))],
    sharePath: str = Query(min_length=1),
):
    if not is_allowed_path(sharePath):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="路径不允许")
    try:
        rows = read_acl(sharePath)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取ACL失败")
    items: list[FsPermissionOut] = []
    for r in rows:
        items.append(
            FsPermissionOut(
                sharePath=sharePath,
                identityName=str(r.get("IdentityName") or ""),
                rights=str(r.get("Rights") or ""),
                accessType=str(r.get("AccessType") or ""),
                isInherited=bool(r.get("IsInherited")),
                inheritanceFlags=str(r.get("InheritanceFlags")) if r.get("InheritanceFlags") is not None else None,
                propagationFlags=str(r.get("PropagationFlags")) if r.get("PropagationFlags") is not None else None,
                updatedAt=None,
            )
        )
    return ok(items)


@router.post("/set", response_model=ApiResponse[dict])
def set_permission(
    body: FsSetPermissionIn,
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.write"))],
):
    if not is_allowed_path(body.sharePath):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="路径不允许")
    target = body.sharePath
    before_state: dict[str, Any] = {"sharePath": body.sharePath, "identityName": body.identityName}
    after_state: dict[str, Any] = {
        "sharePath": body.sharePath,
        "identityName": body.identityName,
        "rights": body.rights,
        "accessType": body.accessType,
        "inheritMode": body.inheritMode,
        "breakInheritance": body.breakInheritance,
    }
    _audit(
        operator=user.username,
        action="fs.permission.set",
        target=target,
        before_state=before_state,
        after_state=after_state,
        success=False,
        message="开始",
    )
    try:
        backup = backup_acl(body.sharePath)
        if body.breakInheritance:
            disable_inheritance_copy(body.sharePath)
        flags = _inherit_flags(body.inheritMode)
        access_type = body.accessType.strip().lower()
        if access_type == "allow":
            grant(body.sharePath, body.identityName, body.rights, flags)
        elif access_type == "deny":
            deny(body.sharePath, body.identityName, body.rights, flags)
        else:
            raise ValueError("accessType 不合法")
        _audit(
            operator=user.username,
            action="fs.permission.set",
            target=target,
            before_state={**before_state, "aclBackup": backup},
            after_state=after_state,
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="fs.permission.set",
            target=target,
            before_state=before_state,
            after_state=after_state,
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="设置失败")


@router.post("/batch_set", response_model=ApiResponse[dict])
def batch_set_permission(
    body: FsBatchSetPermissionIn,
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.write"))],
):
    if not is_allowed_path(body.sharePath):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="路径不允许")
    target = body.sharePath
    after_state: dict[str, Any] = {
        "sharePath": body.sharePath,
        "breakInheritance": body.breakInheritance,
        "items": [
            {
                "identityName": i.identityName,
                "rights": i.rights,
                "accessType": i.accessType,
                "inheritMode": i.inheritMode,
            }
            for i in body.items
        ],
    }
    _audit(
        operator=user.username,
        action="fs.permission.batch_set",
        target=target,
        before_state={"sharePath": body.sharePath},
        after_state=after_state,
        success=False,
        message="开始",
    )
    try:
        backup = backup_acl(body.sharePath)
        if body.breakInheritance:
            disable_inheritance_copy(body.sharePath)
        for i in body.items:
            flags = _inherit_flags(i.inheritMode)
            access_type = i.accessType.strip().lower()
            if access_type == "allow":
                grant(body.sharePath, i.identityName, i.rights, flags)
            elif access_type == "deny":
                deny(body.sharePath, i.identityName, i.rights, flags)
            else:
                raise ValueError("accessType 不合法")
        _audit(
            operator=user.username,
            action="fs.permission.batch_set",
            target=target,
            before_state={"sharePath": body.sharePath, "aclBackup": backup},
            after_state=after_state,
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="fs.permission.batch_set",
            target=target,
            before_state={"sharePath": body.sharePath},
            after_state=after_state,
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="批量设置失败")


@router.post("/remove", response_model=ApiResponse[dict])
def remove_permission(
    body: FsRemovePermissionIn,
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.write"))],
):
    if not is_allowed_path(body.sharePath):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="路径不允许")
    target = body.sharePath
    before_state: dict[str, Any] = {"sharePath": body.sharePath, "identityName": body.identityName}
    after_state: dict[str, Any] = {
        "sharePath": body.sharePath,
        "identityName": body.identityName,
        "breakInheritance": body.breakInheritance,
    }
    _audit(
        operator=user.username,
        action="fs.permission.remove",
        target=target,
        before_state=before_state,
        after_state=after_state,
        success=False,
        message="开始",
    )
    try:
        backup = backup_acl(body.sharePath)
        if body.breakInheritance:
            disable_inheritance_copy(body.sharePath)
        remove(body.sharePath, body.identityName)
        _audit(
            operator=user.username,
            action="fs.permission.remove",
            target=target,
            before_state={**before_state, "aclBackup": backup},
            after_state=after_state,
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="fs.permission.remove",
            target=target,
            before_state=before_state,
            after_state=after_state,
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="移除失败")


@router.post("/sync", response_model=ApiResponse[dict])
def sync_permissions(
    background_tasks: BackgroundTasks,
    user: Annotated[CurrentUser, Depends(require_permission("fs.permission.sync"))],
    sharePath: str = Query(min_length=1),
):
    if not is_allowed_path(sharePath):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="路径不允许")

    _audit(
        operator=user.username,
        action="fs.permission.sync",
        target=sharePath,
        before_state=None,
        after_state={"sharePath": sharePath},
        success=False,
        message="开始",
    )

    def _job() -> None:
        try:
            result = sync_one_path(sharePath)
            write_audit_log(
                operator=user.username,
                action="fs.permission.sync",
                target=sharePath,
                before_state=None,
                after_state=result,
                success=True,
                message="成功",
            )
        except Exception as e:
            write_audit_log(
                operator=user.username,
                action="fs.permission.sync",
                target=sharePath,
                before_state=None,
                after_state={"sharePath": sharePath},
                success=False,
                message=str(e),
            )

    background_tasks.add_task(_job)
    return ok({"queued": True})

