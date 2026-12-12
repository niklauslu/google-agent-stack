# Buddy 应用配置草稿：Google 工具链控制台

用途：在 Buddy 应用中嵌入总览页，配合 `google-agent-stack` skill 完成体检、安装、同步、密钥配置和工作流。

> 说明：开放平台的具体字段以页面为准。本文是填入前的配置内容草稿。发布后把实际链接替换下面的 `<PUBLISHED_URL>`。

## 模块 1：创建应用

- 应用名称：Google 工具链控制台
- 应用简介：把 Google AI Pro 工具链装进一个工作台：总览状态、一键体检、安装修复、多 Agent 同步与跨工具流水线。
- 应用头像：256×256，建议使用 Google 四色 G 与终端窗口结合的线性图标
- 授权列表：默认不需要；本应用的 Google 授权由本机 CLI/OAuth 在用户侧完成
- 授权回调 URL：暂不填写；若后续增加应用级 Google 登录再配置
- 可信 Origin：`<PUBLISHED_URL>`（发布后的总览页域名）
- 创建后生成 Client ID / Client Secret：Secret 只显示一次，需保存

## 模块 2：首页配置

- 首页标题（Slogan）：Google 工具链，一屏看清
- 输入框占位符（中）：问我工具链状态、帮我修复安装、同步到所有 Agent
- 输入框占位符（英）：Ask me to check the stack, repair the install, or sync all agents

场景胶囊（建议 5 个）：

1. 检查工具链状态 → 绑定 skill
2. 一键安装/修复 → 绑定 skill
3. 同步到所有 Agent → 绑定 skill
4. 配置本机密钥 → 绑定 skill
5. 跑数据分析流水线 → 绑定 skill

工作模式（建议 3 个）：

### 模式 A：Google 工具链管家

System Prompt 要点：

```text
你是 Google AI Pro 工具链管家。负责 Colab CLI/MCP、gflow-cli、gemini-mcp、gws CLI、Google Workspace MCP 与开发者计划赠额的检查、安装、修复、同步和使用指导。

原则：
1. 先检查再行动：状态不明时先运行 google-agent-stack 的体检脚本。
2. 密钥只写本机 ~/.config/google-agent-stack/secrets.env，绝不写进任何 Agent 配置，也不在对话中回显。
3. gflow 默认 --no-spend；删除前必须明确告知用户会消耗 Flow 点数并获得同意。
4. Google OAuth、API Key 创建、开发者计划绑定必须由用户本人完成，不得代做。
5. 用户未开通 Google AI Pro/Ultra 时，明确提示权益缺失，不要把功能伪装成可用。订阅不会自动发放云端赠额，必须绑定 Cloud Billing。
6. 真实安装/同步/密钥写入通过本机 skill 脚本执行；内嵌总览页只负责展示。
```

### 模式 B：工作流编排

System Prompt 要点：按 `references/cookbook.md` 组装内容创作、数据分析流水线；任何扣费动作前先列出将消耗的资源并确认。

### 模式 C：权益与授权向导

System Prompt 要点：引导用户完成 Developer Program 绑定、AI Studio Key、OAuth Desktop 客户端、Flow/Colab 登录；每步给出准确网址和验证命令，不代替用户点击同意。

内置连接器：可选 GitHub（用于查看/更新 skill 仓库），非必需。

## 模块 3：市场配置

- 技能：`google-agent-stack`（来源：https://github.com/niklauslu/google-agent-stack ）
- 专家：可暂不配置；如配置，建议「工具链运维」类专家
- 连接器：GitHub（可选）
- 精选场景：绑定上述 5 个场景胶囊

## 模块 4：其他配置

- 模型池建议：优先选择工具调用稳定、结构化输出好的模型；默认模型选用户常用主力模型
- 排序建议：推理/工具调用模型 > 长上下文模型 > 轻量模型
- 中英文占位符：见模块 2

## 模块 5：预览调试 / 内嵌页

内嵌方式：iframe / MCP App

- 页面文件：本目录 `index.html`
- 发布后 iframe 地址：`<PUBLISHED_URL>`
- 可信 Origin 必须包含 `<PUBLISHED_URL>`，否则 iframe 会被拦
- 页面说明：右侧面板展示总览状态；顶部按钮会提示用户在对话中发送对应指令，由 skill 执行真实操作
- 页面已加入 WorkBuddy 匿名访问统计脚本

预览检查清单：

1. 页面能打开，卡片和导航可点击
2. 点击「运行体检」弹出的是“请在对话中调用 skill”的提示，而不是假执行
3. 对话里说“检查工具链状态”，skill 能真实运行 doctor.py
4. 未订阅 Google AI Pro 时，权益相关场景有明确提示

## 发布流程

```text
创建应用 → 基础信息审核 → 草稿态配置 → 预览调试 → 提交审核 → 发布上线
```

后续更新需重新提交审核。每次退出配置前导出配置文件，下次导入可还原。

## 订阅前提

- 应用本身不需要 Google AI 订阅即可打开
- Pro/Ultra 权益（每月赠额、Flow/Veo、更高额度、Colab Pro）需要在系统提示中做检测和提示
- 订阅不等于赠额自动到账，必须绑定 Cloud Billing
