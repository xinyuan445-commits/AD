from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.schemas import AuthLoginIn, AuthLoginOut, CurrentUserOut
from app.core.auth import CurrentUser, get_current_user
from app.core.config import settings
from app.core.password import verify_password
from app.core.response import ApiResponse, ok
from app.db.sqlserver import execute, query

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=ApiResponse[AuthLoginOut])
def login(body: AuthLoginIn):
    if settings.auth_mode.strip().lower() == "dev":
        username = body.username.strip()
        if not username:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="账号不能为空")
        return ok(
            AuthLoginOut(
                token=username,
                username=username,
                displayName=username,
                roleId=1,
            )
        )

    if not settings.db_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="DB 未配置")

    username = body.username.strip()
    rows = query(
        "SELECT TOP 1 UserID, Username, DisplayName, RoleID, IsActive, PasswordSalt, PasswordHash FROM Sys_User WHERE Username = ?",
        (username,),
    )
    if not rows or not bool(rows[0]["IsActive"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号或密码错误")

    salt = rows[0].get("PasswordSalt")
    pw_hash = rows[0].get("PasswordHash")
    if salt is None or pw_hash is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号或密码错误")
    salt_b = bytes(salt)
    hash_b = bytes(pw_hash)
    if not verify_password(body.password, salt=salt_b, expected_hash=hash_b):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号或密码错误")

    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256((settings.secret_key + token).encode("utf-8")).hexdigest()
    expires_at = datetime.utcnow() + timedelta(days=7)
    execute(
        "INSERT INTO Sys_UserToken(UserID, TokenHash, ExpiresAt, CreatedAt) VALUES (?, ?, ?, SYSUTCDATETIME())",
        (int(rows[0]["UserID"]), token_hash, expires_at),
    )
    return ok(
        AuthLoginOut(
            token=token,
            username=str(rows[0]["Username"]),
            displayName=str(rows[0]["DisplayName"]),
            roleId=int(rows[0]["RoleID"]),
        )
    )


@router.get("/me", response_model=ApiResponse[CurrentUserOut])
def me(user: Annotated[CurrentUser, Depends(get_current_user)]):
    if settings.auth_mode.strip().lower() == "dev":
        return ok(CurrentUserOut(username=user.username, displayName=user.username, roleId=user.role_id))

    rows = query("SELECT TOP 1 DisplayName FROM Sys_User WHERE Username = ?", (user.username,))
    display_name = str(rows[0]["DisplayName"]) if rows else user.username
    return ok(CurrentUserOut(username=user.username, displayName=display_name, roleId=user.role_id))


@router.get("/permissions", response_model=ApiResponse[list[str]])
def my_permissions(user: Annotated[CurrentUser, Depends(get_current_user)]):
    if settings.auth_mode.strip().lower() == "dev":
        return ok(
            [
                "ad.user.read",
                "ad.user.write",
                "audit.read",
                "fs.permission.read",
                "fs.permission.write",
                "fs.permission.sync",
                "sys.user.read",
                "sys.user.write",
                "sys.role.read",
                "sys.role.write",
                "sys.permission.read",
            ]
        )
    rows = query(
        """
SELECT p.PermissionKey
FROM Sys_RolePermission rp
JOIN Sys_Permission p ON p.PermissionID = rp.PermissionID
WHERE rp.RoleID = ?
ORDER BY p.PermissionKey
""",
        (user.role_id,),
    )
    return ok([str(r["PermissionKey"]) for r in rows])

