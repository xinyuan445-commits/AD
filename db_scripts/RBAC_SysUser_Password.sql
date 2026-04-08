IF COL_LENGTH(N'dbo.Sys_User', N'PasswordSalt') IS NULL
BEGIN
  ALTER TABLE dbo.Sys_User ADD PasswordSalt VARBINARY(16) NULL;
END;

IF COL_LENGTH(N'dbo.Sys_User', N'PasswordHash') IS NULL
BEGIN
  ALTER TABLE dbo.Sys_User ADD PasswordHash VARBINARY(32) NULL;
END;
