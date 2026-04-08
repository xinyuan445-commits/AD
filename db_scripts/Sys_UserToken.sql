IF OBJECT_ID(N'dbo.Sys_UserToken', N'U') IS NULL
BEGIN
  CREATE TABLE dbo.Sys_UserToken (
    TokenID BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    UserID INT NOT NULL,
    TokenHash CHAR(64) NOT NULL UNIQUE,
    ExpiresAt DATETIME2(0) NULL,
    CreatedAt DATETIME2(0) NOT NULL,
    CONSTRAINT FK_Sys_UserToken_User FOREIGN KEY (UserID) REFERENCES dbo.Sys_User(UserID)
  );
  CREATE INDEX IX_Sys_UserToken_UserID ON dbo.Sys_UserToken(UserID);
  CREATE INDEX IX_Sys_UserToken_ExpiresAt ON dbo.Sys_UserToken(ExpiresAt);
END;

