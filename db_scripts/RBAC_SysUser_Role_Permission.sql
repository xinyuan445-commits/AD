IF OBJECT_ID(N'dbo.Sys_Role', N'U') IS NULL
BEGIN
  RAISERROR(N'缺少表 Sys_Role，请先执行 /db_scripts/Sys_Role.sql', 16, 1);
  RETURN;
END;
IF OBJECT_ID(N'dbo.Sys_User', N'U') IS NULL
BEGIN
  RAISERROR(N'缺少表 Sys_User，请先执行 /db_scripts/Sys_User.sql', 16, 1);
  RETURN;
END;
IF OBJECT_ID(N'dbo.Sys_Permission', N'U') IS NULL
BEGIN
  RAISERROR(N'缺少表 Sys_Permission，请先执行 /db_scripts/Sys_Permission.sql', 16, 1);
  RETURN;
END;
IF OBJECT_ID(N'dbo.Sys_RolePermission', N'U') IS NULL
BEGIN
  RAISERROR(N'缺少表 Sys_RolePermission，请先执行 /db_scripts/Sys_RolePermission.sql', 16, 1);
  RETURN;
END;
IF OBJECT_ID(N'dbo.Sys_UserToken', N'U') IS NULL
BEGIN
  RAISERROR(N'缺少表 Sys_UserToken，请先执行 /db_scripts/Sys_UserToken.sql', 16, 1);
  RETURN;
END;

IF NOT EXISTS (SELECT 1 FROM dbo.Sys_Role WHERE RoleKey = N'admin')
BEGIN
  INSERT INTO dbo.Sys_Role(RoleKey, RoleName, IsBuiltIn, CreatedAt)
  VALUES (N'admin', N'系统管理员', 1, SYSUTCDATETIME());
END;

IF NOT EXISTS (SELECT 1 FROM dbo.Sys_Permission WHERE PermissionKey = N'ad.user.read')
BEGIN
  INSERT INTO dbo.Sys_Permission(PermissionKey, PermissionName, CreatedAt)
  VALUES
  (N'ad.user.read', N'AD用户读取', SYSUTCDATETIME()),
  (N'ad.user.write', N'AD用户写入', SYSUTCDATETIME()),
  (N'audit.read', N'审计日志读取', SYSUTCDATETIME()),
  (N'fs.permission.read', N'共享盘权限读取', SYSUTCDATETIME()),
  (N'fs.permission.write', N'共享盘权限写入', SYSUTCDATETIME()),
  (N'fs.permission.sync', N'共享盘权限同步', SYSUTCDATETIME());
END;

IF NOT EXISTS (SELECT 1 FROM dbo.Sys_Permission WHERE PermissionKey = N'sys.user.read')
BEGIN
  INSERT INTO dbo.Sys_Permission(PermissionKey, PermissionName, CreatedAt)
  VALUES
  (N'sys.user.read', N'系统用户读取', SYSUTCDATETIME()),
  (N'sys.user.write', N'系统用户写入', SYSUTCDATETIME()),
  (N'sys.role.read', N'角色读取', SYSUTCDATETIME()),
  (N'sys.role.write', N'角色写入', SYSUTCDATETIME()),
  (N'sys.permission.read', N'权限读取', SYSUTCDATETIME());
END;

DECLARE @adminRoleId INT = (SELECT TOP 1 RoleID FROM dbo.Sys_Role WHERE RoleKey = N'admin');

INSERT INTO dbo.Sys_RolePermission(RoleID, PermissionID, CreatedAt)
SELECT @adminRoleId, p.PermissionID, SYSUTCDATETIME()
FROM dbo.Sys_Permission p
WHERE NOT EXISTS (
  SELECT 1 FROM dbo.Sys_RolePermission rp WHERE rp.RoleID = @adminRoleId AND rp.PermissionID = p.PermissionID
);

IF NOT EXISTS (SELECT 1 FROM dbo.Sys_User WHERE Username = N'dev')
BEGIN
  INSERT INTO dbo.Sys_User(Username, DisplayName, RoleID, IsActive, CreatedAt)
  VALUES (N'dev', N'dev', @adminRoleId, 1, SYSUTCDATETIME());
END;
