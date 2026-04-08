IF OBJECT_ID(N'dbo.Sys_Permission', N'U') IS NULL
BEGIN
  CREATE TABLE dbo.Sys_Permission (
    PermissionID INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    PermissionKey NVARCHAR(128) NOT NULL UNIQUE,
    PermissionName NVARCHAR(256) NOT NULL,
    CreatedAt DATETIME2(0) NOT NULL
  );
END;

