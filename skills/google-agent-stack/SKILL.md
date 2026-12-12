---
name: google-agent-stack
description: "Manage a local Google AI Pro toolchain (Google Developer Program credits, Colab CLI/MCP, gflow-cli, gemini-mcp, gws CLI, Google Workspace MCP, and companion agent skills). Use when the user asks to set up, check, fix, sync, or use these Google tools across Claude Code, Gemini CLI, Antigravity, Codex, Cursor, VS Code, or WorkBuddy."
---

# Google Agent Stack

## Overview

One control panel for seven Google capabilities: monthly developer credits, Colab cloud runtimes, browser-notebook control, Flow multimodal generation, Gemini API, Workspace CLI, and Workspace MCP. The skill keeps a single MCP definition, a single secrets file, and wrapper scripts so every agent sees the same tools without duplicating credentials.

Canonical paths (relative to the current user):

- `~/.config/google-agent-stack/servers.json` — single MCP server definition
- `~/.config/google-agent-stack/secrets.env` — only place for API keys and OAuth secrets
- `~/.config/google-agent-stack/bin/` — wrappers that inject secrets at startup
- `~/.config/google-agent-stack/sync.py` — fan-out to all installed agents

## Routing

| User intent | Action |
|---|---|
| Check status / “is it installed” | Run `scripts/doctor.py` and report findings |
| Install / repair | Run `scripts/install.py --check`, then `scripts/install.py` |
| Sync to another agent | Edit `servers.json`, then run `~/.config/google-agent-stack/sync.py` |
| Auth / credits / pricing question | Read `references/tools.md` |
| Create GCP project / enable APIs | gcloud CLI can do this; OAuth client creation and API keys stay with the user (see `references/tools.md`) |
| Run a task or needs an example | Read `references/cookbook.md` |
| Generate image/video | Confirm `--no-spend` has been removed from the gflow wrapper first |

## Workflow 1: Health check

Run the bundled script:

```bash
python3 scripts/doctor.py
```

It is read-only. It reports binaries and versions, canonical config, agent MCP coverage, companion skills, and auth status. Never print the contents of `secrets.env`.

## Workflow 2: Install and repair

```bash
python3 scripts/install.py --check
python3 scripts/install.py
```

The installer is idempotent. It installs the CLI tools and Playwright Chromium, generates canonical config and wrappers from the current user's home directory, copies companion skills, and syncs all agents. Browser sign-in, OAuth consent, API key creation, and Developer Program binding must be completed by the user.

## Workflow 3: Multi-agent sync

Edit `~/.config/google-agent-stack/servers.json`, then run:

```bash
python3 ~/.config/google-agent-stack/sync.py
```

Targets: Claude Code, Gemini CLI, Antigravity, Codex, Cursor, VS Code, and WorkBuddy. The script backs up each config with a timestamp before writing. Codex uses `mcp_servers` in TOML, VS Code uses `servers`, the rest use `mcpServers`.

Changing only secrets does not require a sync: restart the agents so wrappers re-read `secrets.env`.

## Workflow 4: Use

Read `references/cookbook.md` for CLI commands and cross-tool pipelines. Before any billable action, state what will be consumed (Flow credits, Gemini API quota, Cloud Run spend). Respect `--no-spend` until the user explicitly agrees to remove it.

## Safety boundaries

- Keep secrets out of every agent config; only `secrets.env` holds them.
- Do not remove `--no-spend` without warning about Flow credit consumption.
- Do not complete Google OAuth, API key creation, or Developer Program binding on the user's behalf.
- Do not overwrite unrelated MCP servers; the sync only touches the four managed names.

## Attribution

This stack assembles first-party Google/Microsoft tools **and third-party community projects** (gflow-cli by ffroliva, gemini-mcp by azmym, google-workspace-mcp by aaronsb). Each tool's upstream repository, maintainer and licence are listed in `references/tools.md` →「来源与出处」— keep that table accurate when adding or swapping tools, and credit upstream when redistributing.

## Resources

- `scripts/doctor.py` — read-only health check
- `scripts/install.py` — idempotent bootstrap/repair
- `scripts/sync.py` — canonical config fan-out (copied to `~/.config/google-agent-stack/sync.py`)
- `references/tools.md` — per-tool setup, auth, cost, pitfalls, and upstream sources
- `references/cookbook.md` — commands and pipelines
