# 原型

这里集中存放 Google Agent Stack 的界面原型与 Buddy 应用配置草稿。

- `google-agent-stack-prototype.html` — 独立控制台原型，按钮为模拟交互
- `../apps/workbuddy/` — Buddy 应用内嵌页与 5 模块配置草稿（已迁至 apps/ 适配层）；真实操作通过对话中的 `google-agent-stack` skill 执行
- `../skills/google-agent-stack/console/index.html` — 统一控制台页：本地服务模式读真实数据，iframe 托管模式自动降级为演示数据

原型都不连接真实密钥，也不执行真实安装。发布或嵌入前请先按 `buddy-app/BUDDY_APP_CONFIG.md` 中的清单检查。
