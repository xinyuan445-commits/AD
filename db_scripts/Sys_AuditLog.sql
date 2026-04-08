IF OBJECT_ID(N'dbo.Sys_AuditLog', N'U') IS NULL
BEGIN
  CREATE TABLE dbo.Sys_AuditLog (
    Id BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    Operator NVARCHAR(128) NOT NULL,
    Action NVARCHAR(128) NOT NULL,
    Target NVARCHAR(512) NOT NULL,
    BeforeState NVARCHAR(MAX) NULL,
    AfterState NVARCHAR(MAX) NULL,
    Success BIT NOT NULL,
    Message NVARCHAR(1024) NOT NULL,
    CreatedAt DATETIME2(0) NOT NULL
  );

  CREATE INDEX IX_Sys_AuditLog_CreatedAt ON dbo.Sys_AuditLog (CreatedAt DESC);
  CREATE INDEX IX_Sys_AuditLog_Operator_CreatedAt ON dbo.Sys_AuditLog (Operator, CreatedAt DESC);
  CREATE INDEX IX_Sys_AuditLog_Action_CreatedAt ON dbo.Sys_AuditLog (Action, CreatedAt DESC);
END;
