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
- **模型选择（2026-12 实测）**：优先 `gemini-3.5-flash-lite` / `gemini-3.5-flash` / `gemini-3.1-pro`；`gemini-2.5-flash-lite` 等旧模型已淘汰，调用会返回无 `candidates` 的响应（表现为解析报错而非明确错误信息），换新模型即好。

## GCP 项目搭建（Agent 可代做的部分）

gcloud CLI（`brew install --cask google-cloud-sdk`，Homebrew 路径 `/opt/homebrew/share/google-cloud-sdk/bin`，doctor.py 会探测该路径）可以由 Agent 代做：创建项目、启用 API、绑定 billing、查询关联状态。**OAuth 客户端创建、API Key、Developer Program 绑定必须用户本人在浏览器完成。**

1. 用户 `gcloud auth login`（浏览器授权，Agent 不可代做）。
2. `gcloud projects create <ID>`：**项目 ID 含 stack 等保留词会被拒**（`google-agent-stack-lc` 实测报 prohibited words），起名避开；建好后 `gcloud config set project <ID>`。
3. `gcloud services enable gmail.googleapis.com drive.googleapis.com calendar-json.googleapis.com sheets.googleapis.com docs.googleapis.com tasks.googleapis.com`。
4. billing：`gcloud billing accounts list` 看现有账号，`gcloud billing projects link <ID> --billing-account=<ID>`。开发者计划赠额**跟着账号走不跟项目**，已领过的账号只需把项目绑到赠额所在的结算账号。
5. 用户浏览器步骤（Agent 只给链接不代做）：
   - 同意屏幕：`console.cloud.google.com/auth/audience?project=<ID>`，External + Test users 加自己邮箱
   - 凭据：`console.cloud.google.com/apis/credentials?project=<ID>`，Desktop app 类型 OAuth Client ID

## Google OAuth 客户端（gws 与 Workspace MCP 共用）

- 客户端 JSON（下载文件名形如 `client_secret_<数字>.json`）安装位置：`~/.config/gws/client_secret.json`（chmod 600）；Client ID/Secret 同时填入 `secrets.env`，占位符确切写法是 `REPLACE_WITH_GOOGLE_OAUTH_CLIENT_ID` / `REPLACE_WITH_GOOGLE_OAUTH_CLIENT_SECRET`。
- 登录报 `403 access_denied`（"尚未完成 Google 验证流程"）：账号不在 Test users，去 Audience 页加上即可，**不要 Publish 应用**（会触发 Google 审核）。
- 授权命令：`gws auth login -s drive,gmail,sheets`（测试态 scope 上限约 25）。
- gws 用法是 `gws <service> <resource> [method] --params '<JSON>'`（如 `gws drive files list`），没有 `gws drive list` 这种短命令。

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

### gflow 登录排障（实测）

- gflow 用**独立 Chrome profile** 启动（用户会以为开错了浏览器——那是正常设计，隔离登录态且规避 Google 风控），必须在该窗口内现场登录并走到 Flow 编辑器页面（能看到输入框和项目列表）才算完成；只登 Google 账号不够。
- 登录成功后 profile 会按账号改名（如 `profile_default` → `profile_<账号名>`）并自动设为默认。
- `Profile locked` 错误：登录进程还持有 profile 锁，停掉后台 `gflow auth login` 再重试即可，无需删锁文件。
- `Flow redirected to landing page` + `missing Chrome-strategy marker`：登录被打断没写完标记，重跑 `gflow auth login --browser chrome` 补写（cookie 还在，很快）。
- `preread_flow_cookies_failed` + 重定向落地页且 auth status 显示已登录：Google 要求"确认是你本人"，CLI 无法清除，按报错里的 remediation_hint 手动带 `--user-data-dir` 开 Chrome 走一遍身份确认。

## 来源与出处

本套工具链组装了官方与第三方项目，出处如下（⚠️ = 第三方社区项目，非 Google 官方）：

| 工具 | 上游仓库 | 出品方 | 许可证 |
|---|---|---|---|
| Colab CLI (`colab`) | [googlecolab/google-colab-cli](https://github.com/googlecolab/google-colab-cli) | Google Colab 官方 | 见仓库 LICENSE |
| Colab MCP | [googlecolab/colab-mcp](https://github.com/googlecolab/colab-mcp) | Google Colab 官方 | 见仓库 LICENSE |
| gflow-cli | [ffroliva/gflow-cli](https://github.com/ffroliva/gflow-cli)（PyPI `gflow-cli`） | ⚠️ 第三方（ffroliva，MIT，有[中文文档](https://github.com/ffroliva/gflow-cli/blob/main/README.zh-CN.md)） | MIT |
| gemini-mcp | [azmym/gemini-mcp](https://github.com/azmym/gemini-mcp) | ⚠️ 第三方（azmym） | 见仓库 LICENSE |
| gws CLI | [googleworkspace/cli](https://github.com/googleworkspace/cli)（npm `@googleworkspace/cli`） | Google Workspace 官方 | Apache-2.0 |
| Google Workspace MCP | [aaronsb/google-workspace-mcp](https://github.com/aaronsb/google-workspace-mcp)（npm `@aaronsb/google-workspace-mcp`） | ⚠️ 第三方（aaronsb） | Apache-2.0 |
| gcloud CLI | [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) | Google 官方 | 专有（免费下载使用） |
| Playwright Chromium | [microsoft/playwright](https://github.com/microsoft/playwright)（gflow 浏览器引擎依赖） | Microsoft 官方 | Apache-2.0 |

**第三方依赖提示**：gflow-cli 与 gemini-mcp 由社区维护，调用 Google 服务用的是你自己的账号凭据/Key，上游若停更或有安全问题会直接影响本套链路——升级前留意其 changelog；Workspace MCP 的 OAuth 测试态 7 天过期限制也是上游行为。

## 备注

- 所有 MCP server 定义只在 `servers.json`，改完运行 `sync.py`，不要逐个 Agent 手改。
