## 文件权限缓存全量同步（计划任务/部署说明）

### 前置条件
- SQL Server 已执行：
  - `/db_scripts/Cache_FilePermission.sql`
  - `/db_scripts/Sys_AuditLog.sql`
  - `/db_scripts/Sys_Role.sql`
  - `/db_scripts/Sys_User.sql`
  - `/db_scripts/Sys_Permission.sql`
  - `/db_scripts/Sys_RolePermission.sql`
  - `/db_scripts/Sys_UserToken.sql`
  - `/db_scripts/RBAC_Seed.sql`
  - `/db_scripts/RBAC_SysUser_Password.sql`
- 后端 `backend/.env` 已配置（不要提交）：
  - `DB_*`
  - `FS_ALLOWED_ROOTS`
  - `FS_SYNC_ROOTS`
  - `FS_SYNC_MAX_DEPTH`
  - `FS_SYNC_MAX_PATHS`

### 手动执行（用于验证）
- 在 `backend/` 目录运行：
  - `python scripts/fs_full_sync.py`

### Windows 计划任务（推荐）
1. 选择运行机器（能访问共享盘 + 能访问 SQL Server）。
2. 创建任务（Task Scheduler）：
   - 触发器：每日低谷期（例如 02:00）
   - 操作：Start a program
     - Program/script：`python`
     - Add arguments：`scripts/fs_full_sync.py`
     - Start in：`C:\Users\Administrator\Desktop\AD\backend`（按实际路径填写）
3. 确保该任务运行账户对共享盘有读取 ACL 权限、对 SQL Server 有写入权限。

### 注意事项
- “查询”默认走 `Cache_FilePermission`，实时 ACL 查询走后端 `GET /api/fs/permissions/live`。
- 全量同步会覆盖写入缓存表；如遇到大目录，建议调小 `FS_SYNC_MAX_DEPTH` 或 `FS_SYNC_MAX_PATHS`。
