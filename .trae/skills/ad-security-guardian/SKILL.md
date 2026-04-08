---
name: AD-Security-Guardian
description: 当编写涉及连接 AD 域、重置密码、操作 Windows 文件共享盘权限 (ACLs) 或数据库写入的 Python 后端代码时触发。
---

# AD-Security-Guardian
## 核心安全与业务底线
- **凭据注入**: 绝对禁止在代码中硬编码任何 IP、账号和密码。所有连接凭据必须从 `.env` 环境变量中读取（如 `os.getenv('AD_PASSWORD')`）。
- **AD 操作**: 使用 `ldap3` 库。任何涉及密码修改或新建用户的操作，必须强制走 LDAPS (端口 636) 加密协议。
- **权限分配 (ACL)**: 生成 PowerShell 或 `icacls` 命令时，必须严格处理继承关系。修改文件夹必须带 `(CI)`，修改文件必须带 `(OI)`。若断开继承，需先备份现有 ACL。
- **强制审计**: 任何写入、修改、删除操作（尤其是重置密码和改权限）的代码逻辑完成后，必须调用操作日志记录函数，将操作人、目标和结果存入 `Sys_AuditLog` 表。