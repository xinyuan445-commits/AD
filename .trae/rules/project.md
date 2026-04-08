# 项目开发规范 (Rules & Guidelines)
**项目名称:** AD & 文件服务器权限管理中心 (AD & File Server Management Center)
**项目目标:** 通过 Web 界面安全、高效地管理 Active Directory 用户/组以及 Windows 文件服务器的共享盘权限，实现操作留痕与权限审计。

---

## 1. 技术栈约束 (Tech Stack)

### 1.1 前端 (Frontend)
* **框架:** React 18+
* **脚手架/UI库:** Ant Design Pro (UmiJS) / Ant Design
* **语言:** TypeScript (严格模式)
* **状态管理:** 优先使用 Umi 内置数据流 (`@umijs/max`) 或 React Context
* **网络请求:** Axios / Umi Request

### 1.2 后端 (Backend)
* **框架:** Python 3.10+ (推荐使用 FastAPI 以支持异步和快速生成接口文档)
* **AD交互库:** `ldap3`
* **Windows远程操作:** `pywinrm` (用于远程执行 PowerShell) / `subprocess` (直接调用本地 `icacls`)
* **数据库ORM:** SQLAlchemy 或原生 SQL (通过 `pyodbc` / `pymssql` 连接 SQL Server)

### 1.3 数据库 (Database)
* **引擎:** Microsoft SQL Server
* **规范:** 所有的表结构修改必须提供完整的 `.sql` 脚本，并统一存放在 `/db_scripts/` 目录下（一表一文件）。

---

## 2. 编码与工程规范 (Coding Standards)

### 2.1 前端规范
* **类型安全:** 禁止使用 `any`。对于 AD 用户、组织架构树 (OU)、权限集等核心业务对象，必须在 `src/types/` 中定义清晰的 `interface`。
* **组件化:** 充分利用 Ant Design Pro 的 `ProTable` 和 `ProForm`。对于复杂的穿梭框（人员-组分配、人员-权限分配），需封装为独立的业务组件。
* **错误处理:** 统一拦截后端的 HTTP 错误状态码，并通过 `message.error` 给予用户友好的中文提示，禁止将后端原始堆栈信息暴露给普通用户。

### 2.2 后端规范
* **代码风格:** 遵循 PEP 8 规范，使用 `Ruff` 或 `Black` 进行代码格式化。
* **依赖管理:** 所有 Python 依赖必须明确记录在 `requirements.txt` 或 `Pipfile`/`pyproject.toml` 中，锁定版本号。
* **接口规范:** 采用 RESTful API 设计风格。返回统一的 JSON 结构，例如：
  ```json
  {
    "code": 200,
    "message": "操作成功",
    "data": {}
  }
  ```

---

## 3. 核心业务逻辑底线 (Business Logic Rules)

### 3.1 AD 域操作
* **安全传输:** 涉及密码重置、新建用户等操作，必须强制使用 **LDAPS (端口 636)** 进行加密通信。

### 3.2 文件服务器权限操作 (ACLs)
* **继承关系明确:** 在处理“批量设置权限”时，必须严格区分并正确传递继承参数：
  * 修改文件: `(OI)` Object Inherit
  * 修改文件夹: `(CI)` Container Inherit
  * 仅限当前目录: 移除/不加继承标志
* **断开继承:** 若业务需要断开父文件夹继承，必须先备份现有 ACL（将继承的权限转为显式权限），再进行增删操作。
* **工具选择:** 优先拼接并调用系统原生的 `icacls.exe` 命令，其次考虑使用 PowerShell 的 `Set-Acl` 脚本。

### 3.3 数据库与同步机制
* **缓存优先:** 文件共享盘的权限查询需优先读取 `Cache_FilePermission` 表。
* **全量同步:** 后端需提供定时任务或独立脚本，每日在业务低谷期将文件服务器的最新 ACL 全量覆盖写入缓存表。

---

## 4. 安全与审计要求 (Security & Auditing)

### 4.1 操作留痕 (必做)
* 任何涉及**写入、修改、删除**的操作（如：新建AD账号、重置密码、修改文件夹权限、修改后台用户角色），都必须在执行业务逻辑前/后，强制向 `Sys_AuditLog` 表写入操作记录。
* 日志必须包含：操作人账号、目标对象、变更前状态、变更后状态、执行结果及时间。

### 4.2 凭据管理约束
* 绝对禁止在前端代码、后端 Python 脚本或 SQL 脚本中硬编码任何敏感信息（如域控 IP、Service Account 密码、数据库连接串）。
* **唯一合法注入方式:** 所有敏感配置必须通过 `.env` 环境变量文件注入，且 `.env` 必须加入 `.gitignore`。

### 4.3 角色权限控制 (RBAC)
* 所有 API 接口必须进行权限校验。不仅要校验用户是否登录（Token），还要校验当前用户的 `RoleID` 是否具备执行该动作的权限。

---

## 5. 测试环境配置基线 (Test Environment Baseline)

本项目本地初始化时，需在后端项目根目录创建 `.env` 文件，并严格按照模板填入测试信息（**严禁将此文件 Commit 到版本库**）。示例仅使用占位符，真实凭据仅通过本地 `.env` 注入。

### `.env` 模板文件内容：
```env
# ==========================================
# AD & 文件服务器管理中心 - 本地开发环境变量配置
# ==========================================

# --- AD 域控测试环境 ---
AD_SERVER_IP=YOUR_AD_IP
AD_DOMAIN=YOUR_DOMAIN
AD_USER=YOUR_DOMAIN\\administrator
AD_PASSWORD=YOUR_PASSWORD

# --- SQL Server 数据库测试环境 ---
DB_SERVER_IP=YOUR_DB_IP
DB_NAME=YOUR_DB_NAME
DB_USER=YOUR_DB_USER
DB_PASSWORD=YOUR_DB_PASSWORD

# --- Web 后端运行配置 ---
API_HOST=0.0.0.0
API_PORT=8000
SECRET_KEY=dev_secret_key_change_in_production

# --- Auth / RBAC ---
AUTH_MODE=dev
BOOTSTRAP_ADMIN_USERNAME=dev
BOOTSTRAP_ADMIN_PASSWORD=CHANGE_ME
```
