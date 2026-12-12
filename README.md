# google-agent-stack

[![skills.sh](https://skills.sh/b/niklauslu/google-agent-stack)](https://skills.sh/niklauslu/google-agent-stack/google-agent-stack)

一个可跨 Agent 复用的 Google AI Pro 工具链技能：安装、体检、修复、同步和常用工作流都收在同一处。

## Install

单项安装（推荐）：

```bash
npx skills add niklauslu/google-agent-stack --skill google-agent-stack
```

全局安装到所有支持的 Agent：

```bash
npx skills add niklauslu/google-agent-stack --skill google-agent-stack -g -y
```

安装技能只会放入 `SKILL.md` 和随附脚本，不会自动安装底层 CLI。让 Agent 执行技能里的安装流程，或手动运行：

```bash
python3 <skill-dir>/scripts/install.py --check
python3 scripts/install.py
```

安装脚本会生成 `~/.config/google-agent-stack/`，把同一份 MCP 定义同步到 Claude Code、Gemini CLI、Antigravity、Codex、Cursor、VS Code 和 WorkBuddy。密钥只写入 `~/.config/google-agent-stack/secrets.env`，不会进入任何 Agent 配置。

## Manage

```bash
npx skills list
npx skills update google-agent-stack
npx skills remove google-agent-stack
npx skills install          # 从 skills-lock.json 恢复项目技能
```

## What it manages

- Google Developer Program 每月赠额绑定指引
- Colab CLI + Colab MCP
- gflow-cli（Flow / Veo / Nano Banana，默认 `--no-spend`）
- gemini-mcp（Deep Research、读文件、TTS、作曲）
- gws CLI + 95 个 Workspace agent skills
- @aaronsb/google-workspace-mcp
- 多 Agent MCP 配置同步

## Credentials

本仓库不包含任何真实密钥，只有占位符。使用前需要自行填写：

- `GEMINI_API_KEY` — Google AI Studio API key
- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`

浏览器登录、OAuth 同意、API Key 生成和开发者计划绑定必须本人完成。

## Layout

```
google-agent-stack/
├── README.md
└── skills/google-agent-stack/
    ├── SKILL.md
    ├── scripts/       # doctor.py, install.py, sync.py
    ├── references/    # tools.md, cookbook.md
    └── assets/
```

## Security

仓库不包含任何真实凭据。安装脚本只会写入占位符；`secrets.env` 会被创建为 `0600` 且不应提交。skills.sh 会对公开仓库做安全扫描，提交前请勿加入 token、cookie 或账号数据。

## License

MIT
