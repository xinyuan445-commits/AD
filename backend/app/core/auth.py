from __future__ import annotations

from dataclasses import dataclass
import hashlib
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from app.core.config import settings
from app.db.sqlserver import query


@dataclass(frozen=True)
class CurrentUser:
    username: str
    role_id: int


def _parse_bearer_token(request: Request) -> str | None:
    auth = request.headers.get("Authorization") or ""
    if not auth:
        return None
    parts = auth.split(" ", 1)
    if len(parts) != 2:
        return None
    scheme, token = parts[0].strip(), parts[1].strip()
    if scheme.lower() != "bearer" or not token:
        return None
    return token


def get_current_user(request: Request) -> CurrentUser:
    token = _parse_bearer_token(request)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    if settings.auth_mode.strip().lower() == "dev":
        return CurrentUser(username=token, role_id=1)

    if not settings.db_password:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="DB 未配置")

    token_hash = hashlib.sha256((settings.secret_key + token).encode("utf-8")).hexdigest()
    rows = query(
        """
SELECT u.Username, u.RoleID
FROM Sys_UserToken t
JOIN Sys_User u ON u.UserID = t.UserID
WHERE t.TokenHash = ? AND u.IsActive = 1 AND (t.ExpiresAt IS NULL OR t.ExpiresAt > SYSUTCDATETIME())
""",
        (token_hash,),
    )
    if not rows:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    return CurrentUser(username=str(rows[0]["Username"]), role_id=int(rows[0]["RoleID"]))


def require_permission(permission_key: str):
    def _dep(user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
        if settings.auth_mode.strip().lower() == "dev":
            allowed = {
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
            }
            if permission_key not in allowed:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权限")
            return user

        rows = query(
            """
SELECT 1 AS Allowed
FROM Sys_RolePermission rp
JOIN Sys_Permission p ON p.PermissionID = rp.PermissionID
WHERE rp.RoleID = ? AND p.PermissionKey = ?
""",
            (user.role_id, permission_key),
        )
        if not rows:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权限")
        return user

    return _dep

