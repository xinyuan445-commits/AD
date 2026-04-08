from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.audit.service import write_audit_log
from app.core.auth import CurrentUser, require_permission
from app.core.config import settings
from app.core.password import hash_password
from app.core.response import ApiResponse, ok
from app.db.sqlserver import execute, query

router = APIRouter(prefix="/api/system", tags=["system"])


def _audit(**kwargs) -> None:
    try:
        write_audit_log(**kwargs)
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="审计写入失败")

def _require_db() -> None:
    if not settings.db_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="DB 未配置")


@router.get("/roles", response_model=ApiResponse[list[dict]])
def list_roles(user: Annotated[CurrentUser, Depends(require_permission("sys.role.read"))]):
    _require_db()
    rows = query("SELECT RoleID, RoleKey, RoleName, IsBuiltIn, CreatedAt FROM Sys_Role ORDER BY RoleID")
    return ok(rows)


@router.post("/roles", response_model=ApiResponse[dict])
def create_role(
    body: dict,
    user: Annotated[CurrentUser, Depends(require_permission("sys.role.write"))],
):
    _require_db()
    role_key = str(body.get("roleKey") or "").strip()
    role_name = str(body.get("roleName") or "").strip()
    if not role_key or not role_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="参数不完整")
    _audit(
        operator=user.username,
        action="sys.role.create",
        target=role_key,
        before_state=None,
        after_state={"roleKey": role_key, "roleName": role_name},
        success=False,
        message="开始",
    )
    try:
        execute(
            "INSERT INTO Sys_Role(RoleKey, RoleName, IsBuiltIn, CreatedAt) VALUES (?, ?, 0, SYSUTCDATETIME())",
            (role_key, role_name),
        )
        _audit(
            operator=user.username,
            action="sys.role.create",
            target=role_key,
            before_state=None,
            after_state={"roleKey": role_key, "roleName": role_name},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="sys.role.create",
            target=role_key,
            before_state=None,
            after_state={"roleKey": role_key, "roleName": role_name},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="创建失败")


@router.get("/permissions", response_model=ApiResponse[list[dict]])
def list_permissions(user: Annotated[CurrentUser, Depends(require_permission("sys.permission.read"))]):
    _require_db()
    rows = query(
        "SELECT PermissionID, PermissionKey, PermissionName, CreatedAt FROM Sys_Permission ORDER BY PermissionID"
    )
    return ok(rows)


@router.get("/roles/{role_id}/permissions", response_model=ApiResponse[list[str]])
def get_role_permissions(
    role_id: int,
    user: Annotated[CurrentUser, Depends(require_permission("sys.role.read"))],
):
    _require_db()
    rows = query(
        """
SELECT p.PermissionKey
FROM Sys_RolePermission rp
JOIN Sys_Permission p ON p.PermissionID = rp.PermissionID
WHERE rp.RoleID = ?
ORDER BY p.PermissionKey
""",
        (role_id,),
    )
    return ok([str(r["PermissionKey"]) for r in rows])


@router.post("/roles/{role_id}/permissions", response_model=ApiResponse[dict])
def set_role_permissions(
    role_id: int,
    body: dict,
    user: Annotated[CurrentUser, Depends(require_permission("sys.role.write"))],
):
    _require_db()
    keys = body.get("permissionKeys")
    if not isinstance(keys, list):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="参数不合法")
    permission_keys = [str(k).strip() for k in keys if str(k).strip()]
    _audit(
        operator=user.username,
        action="sys.role.set_permissions",
        target=str(role_id),
        before_state=None,
        after_state={"roleId": role_id, "permissionKeys": permission_keys},
        success=False,
        message="开始",
    )
    try:
        execute("DELETE FROM Sys_RolePermission WHERE RoleID = ?", (role_id,))
        for k in permission_keys:
            pid_rows = query("SELECT TOP 1 PermissionID FROM Sys_Permission WHERE PermissionKey = ?", (k,))
            if not pid_rows:
                continue
            execute(
                "INSERT INTO Sys_RolePermission(RoleID, PermissionID, CreatedAt) VALUES (?, ?, SYSUTCDATETIME())",
                (role_id, int(pid_rows[0]["PermissionID"])),
            )
        _audit(
            operator=user.username,
            action="sys.role.set_permissions",
            target=str(role_id),
            before_state=None,
            after_state={"roleId": role_id, "permissionKeys": permission_keys},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="sys.role.set_permissions",
            target=str(role_id),
            before_state=None,
            after_state={"roleId": role_id, "permissionKeys": permission_keys},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="保存失败")


@router.get("/users", response_model=ApiResponse[list[dict]])
def list_users(user: Annotated[CurrentUser, Depends(require_permission("sys.user.read"))]):
    _require_db()
    rows = query(
        """
SELECT u.UserID, u.Username, u.DisplayName, u.RoleID, r.RoleName, u.IsActive, u.CreatedAt
FROM Sys_User u
JOIN Sys_Role r ON r.RoleID = u.RoleID
ORDER BY u.UserID
"""
    )
    return ok(rows)


@router.post("/users", response_model=ApiResponse[dict])
def create_user(
    body: dict,
    user: Annotated[CurrentUser, Depends(require_permission("sys.user.write"))],
):
    _require_db()
    username = str(body.get("username") or "").strip()
    display_name = str(body.get("displayName") or "").strip() or username
    role_id = int(body.get("roleId") or 0)
    password = str(body.get("password") or "")
    if not username or role_id <= 0 or not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="参数不完整")
    ph = hash_password(password)
    _audit(
        operator=user.username,
        action="sys.user.create",
        target=username,
        before_state=None,
        after_state={"username": username, "displayName": display_name, "roleId": role_id},
        success=False,
        message="开始",
    )
    try:
        execute(
            """
INSERT INTO Sys_User(Username, DisplayName, RoleID, IsActive, CreatedAt, PasswordSalt, PasswordHash)
VALUES (?, ?, ?, 1, SYSUTCDATETIME(), ?, ?)
""",
            (username, display_name, role_id, ph.salt, ph.hash),
        )
        _audit(
            operator=user.username,
            action="sys.user.create",
            target=username,
            before_state=None,
            after_state={"username": username, "displayName": display_name, "roleId": role_id},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="sys.user.create",
            target=username,
            before_state=None,
            after_state={"username": username, "displayName": display_name, "roleId": role_id},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="创建失败")


@router.post("/users/{user_id}/status", response_model=ApiResponse[dict])
def set_user_status(
    user_id: int,
    body: dict,
    user: Annotated[CurrentUser, Depends(require_permission("sys.user.write"))],
):
    _require_db()
    is_active = bool(body.get("isActive"))
    _audit(
        operator=user.username,
        action="sys.user.set_status",
        target=str(user_id),
        before_state=None,
        after_state={"userId": user_id, "isActive": is_active},
        success=False,
        message="开始",
    )
    try:
        execute("UPDATE Sys_User SET IsActive = ? WHERE UserID = ?", (1 if is_active else 0, user_id))
        _audit(
            operator=user.username,
            action="sys.user.set_status",
            target=str(user_id),
            before_state=None,
            after_state={"userId": user_id, "isActive": is_active},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="sys.user.set_status",
            target=str(user_id),
            before_state=None,
            after_state={"userId": user_id, "isActive": is_active},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="保存失败")


@router.post("/users/{user_id}/role", response_model=ApiResponse[dict])
def set_user_role(
    user_id: int,
    body: dict,
    user: Annotated[CurrentUser, Depends(require_permission("sys.user.write"))],
):
    _require_db()
    role_id = int(body.get("roleId") or 0)
    if role_id <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="参数不合法")
    _audit(
        operator=user.username,
        action="sys.user.set_role",
        target=str(user_id),
        before_state=None,
        after_state={"userId": user_id, "roleId": role_id},
        success=False,
        message="开始",
    )
    try:
        execute("UPDATE Sys_User SET RoleID = ? WHERE UserID = ?", (role_id, user_id))
        _audit(
            operator=user.username,
            action="sys.user.set_role",
            target=str(user_id),
            before_state=None,
            after_state={"userId": user_id, "roleId": role_id},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="sys.user.set_role",
            target=str(user_id),
            before_state=None,
            after_state={"userId": user_id, "roleId": role_id},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="保存失败")


@router.post("/users/{user_id}/reset-password", response_model=ApiResponse[dict])
def reset_user_password(
    user_id: int,
    body: dict,
    user: Annotated[CurrentUser, Depends(require_permission("sys.user.write"))],
):
    _require_db()
    password = str(body.get("password") or "")
    if not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="参数不完整")
    ph = hash_password(password)
    _audit(
        operator=user.username,
        action="sys.user.reset_password",
        target=str(user_id),
        before_state=None,
        after_state={"userId": user_id},
        success=False,
        message="开始",
    )
    try:
        execute("UPDATE Sys_User SET PasswordSalt = ?, PasswordHash = ? WHERE UserID = ?", (ph.salt, ph.hash, user_id))
        _audit(
            operator=user.username,
            action="sys.user.reset_password",
            target=str(user_id),
            before_state=None,
            after_state={"userId": user_id},
            success=True,
            message="成功",
        )
        return ok({})
    except Exception as e:
        _audit(
            operator=user.username,
            action="sys.user.reset_password",
            target=str(user_id),
            before_state=None,
            after_state={"userId": user_id},
            success=False,
            message=str(e),
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="保存失败")
