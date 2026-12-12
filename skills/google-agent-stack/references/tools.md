# 工具速查与坑位

## 总览

| 工具 | 作用 | 安装 | 授权/前提 | 花费注意 |
|---|---|---|---|---|
| Google Developer Program | 领每月云端赠额 | 无需安装，网页加入 | 同一 Google 账号关联 AI 订阅；绑定 Cloud Billing | Pro $10/月、Ultra 最高 $100/月；预付费需先充 ≥$5 且余额>0 |
| Colab CLI | 云端 CPU/GPU/TPU 跑脚本 | `uv tool install google-colab-cli` | 首次运行触发 OAuth | 用 `colab usage` 查余量；`colab run` 跑完自动释放 |
| Colab MCP | 让 Agent 接管浏览器 Colab Notebook | `uvx git+https://github.com/googlecolab/colab-mcp` | 本机浏览器已登录 Colab | 需要客户端支持 `notifications/tools/list_changed` |
| gflow-cli | Flow 视频/图片、角色、放大 | `uv tool install gflow-cli` + Playwright Chromium | `gflow auth login --browser chrome` | 默认 `--no-spend`，生成工具不注册；Veo 消耗 Flow 点数，Nano Banana 走每日配额 |
| gemini-mcp | Deep Research、读文件、TTS、作曲等 | `uvx --from git+https://github.com/azmym/gemini-mcp gemini-mcp` | AI Studio API Key | 仅支持 AI Studio，不支持 Vertex；大文件走 Files API 可能 403，改用 `gemini-2.5-*` |
| gws CLI | 结构化 JSON 操作 Drive/Gmail/Calendar 等 | `npm install -g @googleworkspace/cli` | OAuth 客户端 JSON 放 `~/.config/gws/client_secret.json` | 测试态 scope 上限约 25，限定 `-s drive,gmail,sheets` |
| Google Workspace MCP | 不写脚本地操作 Workspace | `npm install -g @aaronsb/google-workspace-mcp` | `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | OAuth 测试用户 7 天过期，需要浏览器续期；凭据以 0600 JSON 存本机 |

## 领赠额的正确顺序

1. 打开 `developers.google.com/program`，用购买 AI Pro 的账号免费加入。
2. 关联 AI 订阅，激活每月赠额与增强额度。
3. 在 Builders Hub 或 AI Studio 左侧菜单把赠额绑定到 API 项目的 Cloud Billing 账号。
4. 若用预付费，先预付至少 $5 并保持余额 > 0，赠额才会优先抵扣。
5. 买订阅不会自动打钱，不绑定就没有赠额。

## Gemini API Key

- 获取：`aistudio.google.com/app/apikey`
- 新 key 以 `AQ.` 开头，旧 `AIza` 也可用。
- 写入 `~/.config/google-agent-stack/secrets.env` 的 `GEMINI_API_KEY`，不要写进各 Agent 配置。
- 不要复用第三方代理/网关签发的 key；gemini-mcp 只接受 Google AI Studio 签发的 key。
- gemini-mcp 的 `gemini_start_video` 不要作为首选出片方式，视频交给 gflow-cli。

## Google OAuth 客户端（gws 与 Workspace MCP 共用）

1. `console.cloud.google.com/apis/credentials` 创建 **Desktop app** 类型 OAuth 2.0 Client ID。
2. External 应用要在同意屏幕把用户邮箱加入 Test users，否则登录报 Access blocked。
3. 启用需要的 API：Gmail、Calendar、Drive、Sheets、Docs、Tasks、Meet、People（联系人）。
4. gws：下载客户端 JSON 到 `~/.config/gws/client_secret.json`，运行 `gws auth login -s drive,gmail,sheets`。本机无 gcloud 时不能用 `gws auth setup`。
5. Workspace MCP：把 Client ID/Secret 填进 `secrets.env`，然后在 Agent 里调用 `manage_accounts` 认证。

## Colab

- `colab usage` 首次会触发 OAuth；`colab logout` 可切换账号。
- `colab run --gpu T4 train.py` 跑完自动销毁运行时；需要保留时用 `--keep`。
- `colab drivemount` 挂 Google Drive，`colab install` 在 VM 上装依赖。
- 仅支持 macOS / Linux。

## gflow 与安全开关

- `gflow auth login --browser chrome` 登录 Flow；`gflow credits user` 查点数。
- `gflow mcp run --no-spend` 不注册扣费/生成工具，只保留查询与零消耗操作。
- 需要生成时，编辑 `~/.config/google-agent-stack/bin/gflow-mcp` 删除 `--no-spend`，并先告知用户可能消耗点数。
- 固定角色一致性用 `@角色名`，视频点数与图片每日配额分开算。

## 备注

- `gws` 是社区项目；Google 官方另有 `gwscli`，如需迁移可参考 `googleworkspace/cli` README 的对照表。
- 所有 MCP server 定义只在 `servers.json`，改完运行 `sync.py`，不要逐个 Agent 手改。
