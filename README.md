# google-agent-stack

[![skills.sh](https://skills.sh/b/niklauslu/google-agent-stack)](https://skills.sh/niklauslu/google-agent-stack/google-agent-stack)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[English](README.en.md) | 中文

一个可跨 Agent 复用的 Google AI Pro 工具链技能：**一次安装、一份配置、一套密钥**，把 7 项 Google 能力接入 Claude Code、Gemini CLI、Antigravity、Codex、Cursor、VS Code 和 WorkBuddy——不再在七八个网页标签之间当"人肉路由器"。

## 它管理什么

| # | 能力 | 工具 | 花费 |
|---|------|------|------|
| 1 | 每月云端赠额 | Google Developer Program（Pro $10/月、Ultra 最高 $100/月） | 免费 |
| 2 | 云端 GPU 跑脚本 | Colab CLI（跑完自动释放算力） | 消耗 Colab 配额 |
| 3 | 接管浏览器 Notebook | Colab MCP | 消耗 Colab 配额 |
| 4 | Flow 生图/生视频 | gflow-cli（Veo / Nano Banana，默认 `--no-spend`） | Flow 点数 / 每日配额 |
| 5 | Gemini API（研报、读文件、TTS、作曲） | gemini-mcp | 云端赠额优先抵扣 |
| 6 | Workspace 结构化 CLI | gws（Drive / Gmail / Calendar / Sheets / Docs） | 免费 |
| 7 | Workspace MCP | @aaronsb/google-workspace-mcp | 免费 |

## 架构

```
                     ┌────────────────────────────────┐
                     │  ~/.config/google-agent-stack/ │
                     │  servers.json   单一 MCP 定义  │
                     │  secrets.env    唯一密钥存放处 │
                     │  bin/*          注入密钥的包装器 │
                     │  sync.py        多 Agent 扇出  │
                     └───────────────┬────────────────┘
                                     │ sync
     ┌───────────┬───────────┬───────┴─────┬────────┬──────────────────┐
     ▼           ▼           ▼             ▼        ▼                  ▼
Claude Code  Gemini CLI  Antigravity     Codex   Cursor   VS Code / WorkBuddy
```

- **单一事实来源**：MCP 定义只在 `servers.json`，密钥只在 `secrets.env`（0600），改完跑一次 `sync.py` 扇出到全部 Agent（写入前自动备份）。
- **防呆开关**：gflow 的 MCP 包装器默认带 `--no-spend`，不注册任何扣费/生成工具；解除前技能会强制先告知点数消耗。
- **安全边界**：浏览器登录、OAuth 同意、API Key 创建、开发者计划绑定一律留给用户本人完成，脚本绝不触碰。

## 快速开始

```bash
# 1. 安装技能（只放 SKILL.md + 脚本，不自动装底层 CLI）
npx skills add niklauslu/google-agent-stack --skill google-agent-stack
# 或全局安装到所有支持的 Agent：
npx skills add niklauslu/google-agent-stack --skill google-agent-stack -g -y

# 2. 让你的 Agent 按技能执行安装（幂等，可反复跑）
python3 <skill-dir>/scripts/install.py --check   # 只读预检
python3 <skill-dir>/scripts/install.py           # 装 CLI + 生成配置 + 同步

# 3. 体检
python3 <skill-dir>/scripts/doctor.py            # 只读，报告缺失项与下一步
```

之后按 doctor 提示补齐三类人工步骤：填 `secrets.env`、浏览器授权（`gws auth login` / `gflow auth login` / `colab usage`）、在 [Developers Program](https://developers.google.com/program) 网页绑定赠额。完整的 GCP 项目搭建、OAuth 配置与排障见 [`references/tools.md`](skills/google-agent-stack/references/tools.md)，跨工具流水线见 [`references/cookbook.md`](skills/google-agent-stack/references/cookbook.md)。

## 管理

```bash
npx skills list
npx skills update google-agent-stack
npx skills remove google-agent-stack
npx skills install          # 从 skills-lock.json 恢复项目技能
```

## Credentials

本仓库不含任何真实密钥，只有占位符。使用前需自行填入 `~/.config/google-agent-stack/secrets.env`：

| 变量 | 来源 |
|------|------|
| `GEMINI_API_KEY` | [AI Studio](https://aistudio.google.com/app/apikey) |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | [Cloud Console 凭据页](https://console.cloud.google.com/apis/credentials)，Desktop app 类型 |

## 排障速查

| 症状 | 解法 |
|------|------|
| `gws` 登录报 `403 access_denied` | OAuth 同意屏幕的 Test users 没加你的邮箱；加上即可，**不要 Publish**（会触发 Google 审核） |
| gflow 打开的 Chrome"不是我的浏览器" | 有意设计：独立 profile 隔离登录态、规避风控；在该窗口内登录到 Flow 编辑器页面才算完成 |
| gflow `Profile locked` | 登录进程还持有锁；停掉后台 `gflow auth login` 重试 |
| gflow 重定向到落地页 | 登录被打断没写完标记，重跑 `gflow auth login --browser chrome`（cookie 还在，很快） |
| Gemini 调用无 `candidates` | 模型已淘汰（如 `gemini-2.5-flash-lite`）；换 `gemini-3.5-*` 或 `3.1-pro` |
| `gcloud projects create` 报 prohibited words | 项目 ID 含保留词，换个名字 |
| 开发者计划赠额没生效 | 赠额**跟账号不跟项目**：用 `gcloud billing projects link` 把新项目绑到赠额所在的结算账号 |

更多细节见 [`references/tools.md`](skills/google-agent-stack/references/tools.md)。

## Roadmap

- [ ] **ZCode 插件形态**：把技能打包为 ZCode 插件，随插件分发 MCP 定义与脚本
- [ ] **Web 控制台**：配合技能的本地控制台页面——可视化体检结果、密钥填写、各 Agent 同步状态、Flow 点数与赠额余量一览
- [ ] 更多 Agent 目标（OpenCode、Qoder 等）

## Layout

```
google-agent-stack/
├── README.md            # 中文文档（本文件）
├── README.en.md         # English docs
├── LICENSE              # MIT
└── skills/google-agent-stack/
    ├── SKILL.md         # 技能入口与路由
    ├── scripts/         # doctor.py / install.py / sync.py
    ├── references/      # tools.md（工具与坑位）/ cookbook.md（命令与流水线）
    └── assets/
```

## Security

仓库不包含任何真实凭据。安装脚本只写入占位符；`secrets.env` 创建为 `0600` 且不应提交。skills.sh 会对公开仓库做安全扫描，提交前请勿加入 token、cookie 或账号数据。

## License

MIT
