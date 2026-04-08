# AD & 文件服务器权限管理中心

通过 Web 界面安全管理 Active Directory（用户/组/OU）与 Windows 文件共享盘 ACL，并将关键操作写入 `Sys_AuditLog` 留痕审计。

## 目录结构
- `backend/`：FastAPI 后端（Python 3.10+）
- `frontend/`：前端（React + Ant Design Pro / Umi Max）
- `db_scripts/`：SQL Server 表结构/初始化脚本（一表一文件）
- `docs/`：运维与使用说明

## 运行前准备

### 1) 数据库（SQL Server）
执行以下脚本（按需/按顺序）：

**审计与文件权限缓存**
- `db_scripts/Sys_AuditLog.sql`
- `db_scripts/Cache_FilePermission.sql`

**RBAC（表结构一表一文件）**
- `db_scripts/Sys_Role.sql`
- `db_scripts/Sys_User.sql`
- `db_scripts/Sys_Permission.sql`
- `db_scripts/Sys_RolePermission.sql`
- `db_scripts/Sys_UserToken.sql`
- `db_scripts/RBAC_SysUser_Password.sql`
- `db_scripts/RBAC_Seed.sql`

备注：
- `db_scripts/RBAC_SysUser_Role_Permission.sql` 目前仅用于检查依赖表是否存在 + 补 seed（保留兼容，不建议再用它创建表）。

### 2) 后端环境变量（backend/.env）
复制 `backend/.env.example` 为 `backend/.env`，并按你的环境填写（不要提交 `.env` 到仓库）。

关键项（常用）：
- **服务**：`API_HOST`、`API_PORT`
- **鉴权/权限**：`AUTH_MODE=dev|db`、`SECRET_KEY`
- **SQL Server**：`DB_SERVER_IP`、`DB_NAME`、`DB_USER`、`DB_PASSWORD`
- **AD/LDAPS**：`AD_SERVER_IP`、`AD_DOMAIN`、`AD_USER`、`AD_PASSWORD`（涉及新建用户/改密码必须走 LDAPS）
- **文件权限**：
  - `FS_ALLOWED_ROOTS`：允许操作的根路径白名单（分号分隔）
  - `FS_SYNC_ROOTS`：全量同步根路径（分号分隔）
  - `FS_ACL_BACKUP_DIR`：ACL 备份目录
  - `FS_SYNC_MAX_DEPTH` / `FS_SYNC_MAX_PATHS`：同步限制

## 启动方式

### 后端（FastAPI）
在 `backend/` 目录：

1. 安装依赖
   - 创建虚拟环境并安装 `requirements.txt`
2. 启动服务
   - `python -m uvicorn app.main:app --host 0.0.0.0 --port 8000`

默认接口前缀：`/api/*`。

### 前端（Umi Max）
在 `frontend/` 目录：

1. 安装依赖
   - `npm install`
2. 启动开发服务
   - `npm run dev`

默认地址：`http://localhost:8001/`

## 鉴权与 RBAC

### DEV 模式（快速联调）
`AUTH_MODE=dev`
- 登录：前端登录页输入任意用户名/密码即可（后端返回 token=用户名）
- 权限：默认拥有全部权限键（用于开发联调）

### DB 模式（生产/准生产）
`AUTH_MODE=db`
- 登录：`POST /api/auth/login` 会校验 `Sys_User` 的 PBKDF2 密码（`PasswordSalt/PasswordHash`），并发放 Token 写入 `Sys_UserToken`
- 权限：按 `Sys_User.RoleID -> Sys_RolePermission -> Sys_Permission` 校验

初始化管理员（建议 DB 模式首次部署执行）：
- 确保已执行 RBAC 表结构脚本与 `RBAC_Seed.sql`
- 在 `backend/.env` 配置：
  - `BOOTSTRAP_ADMIN_USERNAME`
  - `BOOTSTRAP_ADMIN_PASSWORD`
- 执行：
  - `python scripts/bootstrap_admin.py`

## 文件共享盘权限（ACL）

### 查询
- 缓存查询（默认，缓存优先）：`GET /api/fs/permissions?sharePath=...`
- 实时查询（不走缓存）：`GET /api/fs/permissions/live?sharePath=...`

### 设置/移除
- 单条设置：`POST /api/fs/permissions/set`（支持 allow/deny、继承范围、断继承前备份、审计）
- 批量设置：`POST /api/fs/permissions/batch_set`
- 移除主体：`POST /api/fs/permissions/remove`

安全说明：
- 所有共享盘相关接口会对 `sharePath` 做白名单校验（`FS_ALLOWED_ROOTS`），不在白名单内直接拒绝。

### 同步缓存
- 单路径同步：`POST /api/fs/permissions/sync?sharePath=...`（后台任务）
- 全量同步：`POST /api/fs/sync/full`（后台任务）
- 脚本：`python backend/scripts/fs_full_sync.py`

计划任务部署说明：
- `docs/ops/fs_full_sync_task.md`

## 常用页面
- 登录：`/login`
- AD 用户：`/ad/users`（新建用户支持 OU 树选择）
- OU 树：`/ad/ou`
- AD 组：`/ad/groups`
- 共享盘权限：`/fs/permissions`
- 审计日志：`/audit/logs`
- 系统用户/角色：`/system/users`、`/system/roles`

## 注意事项
- 不要在代码、SQL、README 或任何文档中写入真实密码/连接串，统一通过本地 `.env` 注入。
- 生产环境务必使用 `AUTH_MODE=db` 并替换 `SECRET_KEY`。
