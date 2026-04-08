from __future__ import annotations

import os

from app.core.config import settings
from app.core.password import hash_password
from app.db.sqlserver import execute, query


def main() -> None:
    if not settings.db_password:
        raise RuntimeError("DB 未配置")
    username = (os.getenv("BOOTSTRAP_ADMIN_USERNAME") or "").strip()
    password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD") or ""
    if not username or not password:
        raise RuntimeError("缺少 BOOTSTRAP_ADMIN_USERNAME/BOOTSTRAP_ADMIN_PASSWORD")

    role_rows = query("SELECT TOP 1 RoleID FROM Sys_Role WHERE RoleKey = N'admin'")
    if not role_rows:
        raise RuntimeError("未找到 admin 角色，请先执行 RBAC_SysUser_Role_Permission.sql")
    role_id = int(role_rows[0]["RoleID"])

    ph = hash_password(password)

    user_rows = query("SELECT TOP 1 UserID FROM Sys_User WHERE Username = ?", (username,))
    if user_rows:
        execute(
            "UPDATE Sys_User SET PasswordSalt = ?, PasswordHash = ?, IsActive = 1 WHERE Username = ?",
            (ph.salt, ph.hash, username),
        )
    else:
        execute(
            "INSERT INTO Sys_User(Username, DisplayName, RoleID, IsActive, CreatedAt, PasswordSalt, PasswordHash) VALUES (?, ?, ?, 1, SYSUTCDATETIME(), ?, ?)",
            (username, username, role_id, ph.salt, ph.hash),
        )

    print({"bootstrapped": True, "username": username})


if __name__ == "__main__":
    main()

