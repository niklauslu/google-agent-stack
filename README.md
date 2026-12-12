# google-agent-stack

[![skills.sh](https://skills.sh/b/niklauslu/google-agent-stack)](https://skills.sh/niklauslu/google-agent-stack/google-agent-stack)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
English | [中文](README.zh.md)

A cross-agent skill for the Google AI Pro toolchain: **install once, one config, one secrets file** — wiring 7 Google capabilities into Claude Code, Gemini CLI, Antigravity, Codex, Cursor, VS Code, and WorkBuddy, so you stop being a human router across a dozen browser tabs.

## What it manages

| # | Capability | Tool | Cost |
|---|-----------|------|------|
| 1 | Monthly cloud credits | Google Developer Program (Pro $10/mo, Ultra up to $100/mo) | Free |
| 2 | Cloud GPU scripts | Colab CLI (auto-releases runtime when done) | Colab quota |
| 3 | Browser notebook control | Colab MCP | Colab quota |
| 4 | Flow image/video generation | gflow-cli (Veo / Nano Banana, `--no-spend` by default) | Flow credits / daily quota |
| 5 | Gemini API (research, file reading, TTS, music) | gemini-mcp | Deducted from monthly credits |
| 6 | Workspace structured CLI | gws (Drive / Gmail / Calendar / Sheets / Docs) | Free |
| 7 | Workspace MCP | @aaronsb/google-workspace-mcp | Free |

## Architecture

```
                     ┌────────────────────────────────┐
                     │  ~/.config/google-agent-stack/ │
                     │  servers.json   single MCP def │
                     │  secrets.env    only key store │
                     │  bin/*          secret-injecting wrappers
                     │  sync.py        fan-out to agents
                     └───────────────┬────────────────┘
                                     │ sync
     ┌───────────┬───────────┬───────┴─────┬────────┬──────────────────┐
     ▼           ▼           ▼             ▼        ▼                  ▼
Claude Code  Gemini CLI  Antigravity     Codex   Cursor   VS Code / WorkBuddy
```

- **Single source of truth**: MCP definitions live only in `servers.json`, keys only in `secrets.env` (0600). After a change, one `sync.py` run fans out to every agent (configs backed up before writing).
- **Guardrail**: the gflow MCP wrapper ships with `--no-spend` — no billing or generation tools are registered; the skill forces a credits warning before removing it.
- **Safety boundaries**: browser sign-in, OAuth consent, API key creation, and Developer Program binding are always left to the user; scripts never touch them.

## Quick start

```bash
# 1. Install the skill (SKILL.md + scripts only; CLI tools are not auto-installed)
npx skills add niklauslu/google-agent-stack --skill google-agent-stack
# or globally into all supported agents:
npx skills add niklauslu/google-agent-stack --skill google-agent-stack -g -y

# 2. Have your agent run the install flow (idempotent, safe to re-run)
python3 <skill-dir>/scripts/install.py --check   # read-only preflight
python3 <skill-dir>/scripts/install.py           # install CLIs, generate config, sync

# 3. Health check
python3 <skill-dir>/scripts/doctor.py            # read-only, reports gaps and next steps
```

Then follow doctor's prompts for the three human-only steps: fill `secrets.env`, browser auth (`gws auth login` / `gflow auth login` / `colab usage`), and binding credits on the [Developer Program](https://developers.google.com/program) site. Full GCP project setup, OAuth configuration, and troubleshooting live in [`references/tools.md`](skills/google-agent-stack/references/tools.md); cross-tool pipelines in [`references/cookbook.md`](skills/google-agent-stack/references/cookbook.md).

## Manage

```bash
npx skills list
npx skills update google-agent-stack
npx skills remove google-agent-stack
npx skills install          # restore project skills from skills-lock.json
```

## Credentials

This repository contains no real keys, only placeholders. Fill `~/.config/google-agent-stack/secrets.env` yourself:

| Variable | Source |
|----------|--------|
| `GEMINI_API_KEY` | [AI Studio](https://aistudio.google.com/app/apikey) |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | [Cloud Console credentials](https://console.cloud.google.com/apis/credentials), Desktop app type |

## Troubleshooting cheat sheet

| Symptom | Fix |
|---------|-----|
| `gws` login fails with `403 access_denied` | Your email is missing from the OAuth consent screen's Test users; add it. **Do not Publish** the app (triggers Google review) |
| gflow opens a Chrome that "isn't mine" | By design: an isolated profile keeps login state separate and avoids Google risk controls; sign in inside that window until the Flow editor loads |
| gflow `Profile locked` | The login process still holds the lock; stop the background `gflow auth login` and retry |
| gflow redirects to the landing page | Login was interrupted before the marker was written; re-run `gflow auth login --browser chrome` (cookies persist, quick) |
| Gemini call returns no `candidates` | Deprecated model (e.g. `gemini-2.5-flash-lite`); switch to `gemini-3.5-*` or `3.1-pro` |
| `gcloud projects create` says prohibited words | Project ID contains a reserved word; pick another name |
| Developer Program credits not applied | Credits **follow the account, not the project**: `gcloud billing projects link` the new project to the billing account holding the credits |

More detail in [`references/tools.md`](skills/google-agent-stack/references/tools.md).

## Roadmap

- [ ] **ZCode plugin**: package the skill as a ZCode plugin, shipping MCP definitions and scripts with it
- [ ] **Web console**: a local console page alongside the skill — visual health check, key entry, per-agent sync status, Flow credit and cloud-credit balances at a glance
- [ ] More agent targets (OpenCode, Qoder, etc.)

## Layout

```
google-agent-stack/
├── README.md            # English docs (this file)
├── README.zh.md         # Chinese docs
├── LICENSE              # MIT
└── skills/google-agent-stack/
    ├── SKILL.md         # skill entrypoint and routing
    ├── scripts/         # doctor.py / install.py / sync.py
    ├── references/      # tools.md (tools & pitfalls) / cookbook.md (commands & pipelines)
    └── assets/
```

## Security

No real credentials are stored in this repository. The installer writes placeholders only; `secrets.env` is created `0600` and must not be committed. skills.sh scans public repos for secrets — never commit tokens, cookies, or account data.

## License

MIT
