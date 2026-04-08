IF OBJECT_ID(N'dbo.Cache_FilePermission', N'U') IS NULL
BEGIN
  CREATE TABLE dbo.Cache_FilePermission (
    Id BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    SharePath NVARCHAR(1024) NOT NULL,
    IdentityName NVARCHAR(256) NOT NULL,
    Rights NVARCHAR(256) NOT NULL,
    AccessType NVARCHAR(32) NOT NULL,
    IsInherited BIT NOT NULL,
    InheritanceFlags NVARCHAR(64) NULL,
    PropagationFlags NVARCHAR(64) NULL,
    UpdatedAt DATETIME2(0) NOT NULL
  );

  CREATE INDEX IX_Cache_FilePermission_SharePath ON dbo.Cache_FilePermission (SharePath);
  CREATE INDEX IX_Cache_FilePermission_IdentityName ON dbo.Cache_FilePermission (IdentityName);
END;
