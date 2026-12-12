#!/usr/bin/env python3
"""Sync the canonical MCP server definitions into every installed agent config.

The canonical source is ~/.config/google-agent-stack/servers.json. Secrets are
never written into agent configs; wrapper scripts in the same directory inject
them from secrets.env at startup.
"""
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

try:
    import tomllib
except ImportError:
    tomllib = None

HOME = Path.home()
BASE = HOME / ".config/google-agent-stack"
STAMP = datetime.now().strftime("%Y%m%d-%H%M%S")
SERVERS_PATH = BASE / "servers.json"

JSON_TARGETS = [
    (HOME / ".claude.json", "mcpServers", "Claude Code"),
    (HOME / ".gemini/settings.json", "mcpServers", "Gemini CLI"),
    (HOME / ".gemini/config/mcp_config.json", "mcpServers", "Antigravity"),
    (HOME / ".cursor/mcp.json", "mcpServers", "Cursor"),
    (HOME / ".vscode/mcp.json", "servers", "VS Code"),
    (HOME / ".workbuddy/connectors/default/mcp.json", "mcpServers", "WorkBuddy"),
]
CODEX = HOME / ".codex/config.toml"


def backup(path):
    if path.exists():
        shutil.copy2(path, f"{path}.bak.{STAMP}")


def load_json(path, default):
    if not path.exists():
        return default
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return default
    return json.loads(text)


def sync_json(path, key, label):
    cfg = load_json(path, {})
    cfg.setdefault(key, {})
    for name, value in SERVERS.items():
        cfg[key][name] = value
    path.parent.mkdir(parents=True, exist_ok=True)
    backup(path)
    path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK  {label}: {path} [{key}]")


def sync_codex():
    if not CODEX.exists():
        print(f"SKIP Codex: {CODEX} not found")
        return
    text = CODEX.read_text(encoding="utf-8")
    backup(CODEX)
    names = "|".join(re.escape(n) for n in SERVERS)
    pattern = re.compile(
        rf"^\[mcp_servers\.(?:{names})(?:\.[^\]]*)?\]\s*$\n?"
        rf"(?:(?!^\[).*\n?)*",
        re.MULTILINE,
    )
    text = pattern.sub("", text).rstrip() + "\n\n"
    for name, value in SERVERS.items():
        text += f"[mcp_servers.{name}]\n"
        text += f"command = {json.dumps(value['command'])}\n"
        text += f"args = {json.dumps(value.get('args', []))}\n\n"
    CODEX.write_text(text, encoding="utf-8")
    print(f"OK  Codex: {CODEX} [mcp_servers]")


if not SERVERS_PATH.exists():
    raise SystemExit(f"Missing canonical config: {SERVERS_PATH}")
SERVERS = json.loads(SERVERS_PATH.read_text(encoding="utf-8"))["mcpServers"]

for path, key, label in JSON_TARGETS:
    sync_json(path, key, label)
sync_codex()
print("DONE")
