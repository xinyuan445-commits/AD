IF OBJECT_ID(N'dbo.Sys_RolePermission', N'U') IS NULL
BEGIN
  CREATE TABLE dbo.Sys_RolePermission (
    RoleID INT NOT NULL,
    PermissionID INT NOT NULL,
    CreatedAt DATETIME2(0) NOT NULL,
    CONSTRAINT PK_Sys_RolePermission PRIMARY KEY (RoleID, PermissionID),
    CONSTRAINT FK_Sys_RolePermission_Role FOREIGN KEY (RoleID) REFERENCES dbo.Sys_Role(RoleID),
    CONSTRAINT FK_Sys_RolePermission_Permission FOREIGN KEY (PermissionID) REFERENCES dbo.Sys_Permission(PermissionID)
  );
  CREATE INDEX IX_Sys_RolePermission_PermissionID ON dbo.Sys_RolePermission(PermissionID);
END;

