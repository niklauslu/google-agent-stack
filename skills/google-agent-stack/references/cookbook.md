# 常用命令与流水线

## CLI 速查

```bash
# 体检与同步
python3 scripts/doctor.py
python3 ~/.config/google-agent-stack/sync.py

# 额度与账号
colab usage
gflow credits user
gws auth status
gflow auth status

# Colab 云端跑脚本
colab new -s trainer --gpu A100
colab install -s trainer torch transformers
colab exec -s trainer -f train.py
colab download -s trainer checkpoints/model.bin ./model.bin
colab stop -s trainer
colab run --gpu T4 train.py            # 临时任务，跑完自动释放

# Workspace
gws drive files list --params '{"pageSize": 10}'
gws gmail users threads list --params '{"userId": "me", "q": "is:unread"}'
gws auth login -s drive,gmail,sheets

# GCP 项目与 billing（Agent 可代做）
gcloud billing accounts list
gcloud billing projects link <PROJECT_ID> --billing-account=<ACCOUNT_ID>
gcloud services enable gmail.googleapis.com drive.googleapis.com calendar-json.googleapis.com sheets.googleapis.com docs.googleapis.com tasks.googleapis.com

# Gemini API 直测（key 从 secrets.env 读，勿打印）
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=$GEMINI_API_KEY" \
  -H 'Content-Type: application/json' -d '{"contents":[{"parts":[{"text":"ping"}]}]}'
```

## Agent 内可直接使用的 prompt

### 内容创作一条龙

```text
帮我完成这一期内容生产：
1. 用 gemini 联网搜索【选题关键词】最新资料并结合本地【文档路径】，出 60 秒脚本和 3 个封面提示词；
2. 用 gflow 的 Nano Banana 生成 3 张 16:9 封面候选图（先确认已解除 --no-spend）；
3. 等我挑定并核查剩余 Flow 点数确认后，再用 Veo 出分镜视频；
4. 定稿后用 google-workspace 把脚本写入 Drive 的【目录名】，并在日历建【发布时间】提醒。
```

### 数据分析与自动关机

```text
帮我跑完这次分析任务：
1. 先用 gws 从 Google Drive 拉取最新的【文件名】到当前目录；
2. 启动一台 Colab T4 GPU 运行时并验证显卡可用，运行【脚本名】，缺依赖自动补装；
3. 把结果图表和权重下载到本地，并上传一份摘要回 Drive 的【目标目录】；
4. 立刻释放这台 Colab 机器并回报状态。
```

### 日程与邮件速览

```text
用 google-workspace 查今天的日历安排，并总结最近 5 封未读邮件。
```

## 跨 Agent 使用注意

- 4 个 MCP server 在所有 Agent 里同名：colab-mcp、gflow-cli、gemini、google-workspace。
- 密钥只在 `~/.config/google-agent-stack/secrets.env`，各 Agent 重启后由包装脚本读取。
- WorkBuddy 新增 MCP 后可能需要在连接器管理页点信任/启用。
- Codex 用 `mcp_servers`，VS Code 用 `servers`，其余用 `mcpServers`，同步脚本已处理差异。
- 如果某个 Agent 看不到工具，先跑 `doctor.py`，不要直接改 Agent 配置。

## 扣费前检查清单

1. Flow 视频点数是否足够：`gflow credits user`
2. 是否已解除 `--no-spend`，且用户明确同意消耗
3. Gemini API Key 是真实 AI Studio key，不是代理 key
4. Cloud Billing 赠额已绑定，预付费余额 > 0
