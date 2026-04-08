---
name: AntDesignPro-Expert
description: 当需要编写、修改前端 React 页面、业务组件、数据表格或表单时触发。
---

# AntDesignPro-Expert
## 核心规则
- **框架偏好**: 必须使用 React 18+ 和 Ant Design Pro 组件库。
- **组件选择**: 遇到表格展示必须优先使用 `ProTable`；遇到表单提交优先使用 `ProForm` 或 `ModalForm`。
- **类型安全**: 严格使用 TypeScript。必须为 API 响应和组件 Props 定义明确的 `interface`，绝对禁止使用 `any`。
- **错误处理**: 拦截后端非 200 状态码，统一使用 `message.error()` 提示中文错误信息，不要暴露原始堆栈。
- **样式**: 尽量使用 Ant Design 的 Token 变量，减少自定义 CSS 写法。