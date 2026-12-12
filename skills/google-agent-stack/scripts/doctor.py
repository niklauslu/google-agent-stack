#!/usr/bin/env python3
"""Read-only health check for Google Agent Stack."""
import json
import os
import shutil
import stat
import subprocess
from pathlib import Path

try:
    import tomllib
except ImportError:
    tomllib = None

HOME = Path.home()
BASE = HOME / ".config/google-agent-stack"
NAMES = ["colab-mcp", "gflow-cli", "gemini", "google-workspace"]
AGENTS = [
    ("Claude Code", HOME / ".claude.json", "mcpServers"),
    ("Gemini CLI", HOME / ".gemini/settings.json", "mcpServers"),
    ("Antigravity", HOME / ".gemini/config/mcp_config.json", "mcpServers"),
    ("Cursor", HOME / ".cursor/mcp.json", "mcpServers"),
    ("VS Code", HOME / ".vscode/mcp.json", "servers"),
    ("WorkBuddy", HOME / ".workbuddy/connectors/default/mcp.json", "mcpServers"),
]
SKILL_DIRS = [
    HOME / ".claude/skills",
    HOME / ".gemini/skills",
    HOME / ".codex/skills",
    HOME / ".cursor/skills",
    HOME / ".vscode/skills",
    HOME / ".workbuddy/skills",
]


def heading(text):
    print(f"\n== {text} ==")


def check_bins():
    heading("Binaries")
    for name in ["uv", "uvx", "colab", "gflow", "gws", "google-workspace-mcp", "node", "npm", "gcloud"]:
        p = shutil.which(name)
        if not p and name == "gcloud":
            brew_gcloud = Path("/opt/homebrew/share/google-cloud-sdk/bin/gcloud")
            if brew_gcloud.exists():
                p = str(brew_gcloud)
        if not p:
            print(f"[MISS] {name}")
            continue
        note = ""
        if name == "node":
            try:
                v = subprocess.check_output([p, "--version"], text=True, timeout=5).strip().lstrip("v")
                major, minor = (int(x) for x in v.split(".")[:2])
                note = "OK" if (major, minor) >= (22, 12) else f"too old: {v}"
            except Exception as e:
                note = f"version check failed: {e}"
        print(f"[ OK ] {name}: {p} {note}")
    chrome_paths = [
        Path("/Applications/Google Chrome.app"),
        Path("/usr/bin/google-chrome"),
        Path("/usr/bin/chromium"),
    ]
    found = [p for p in chrome_paths if p.exists()] or [Path(p) for p in [shutil.which("google-chrome"), shutil.which("chromium")] if p]
    print(f"[{' OK ' if found else 'MISS'}] Chrome/Chromium: {found[0] if found else 'not found'}")
    pw = list((HOME / "Library/Caches/ms-playwright").glob("chromium-*"))
    if not pw:
        pw = list((HOME / ".cache/ms-playwright").glob("chromium-*"))
    print(f"[{' OK ' if pw else 'MISS'}] Playwright Chromium: {len(pw)} dirs")


def check_stack():
    heading("Canonical config")
    required = ["servers.json", "secrets.env", "sync.py", "bin/colab-mcp", "bin/gflow-mcp",
                "bin/gemini-mcp", "bin/google-workspace-mcp"]
    for rel in required:
        p = BASE / rel
        if not p.exists():
            print(f"[MISS] {rel}")
            continue
        mode = stat.S_IMODE(p.stat().st_mode)
        extra = ""
        if rel == "secrets.env":
            extra = f"mode {oct(mode)}"
        elif rel.endswith(".py") or "/bin/" in rel:
            extra = "executable" if mode & stat.S_IXUSR else "NOT executable"
        print(f"[ OK ] {rel} {extra}")
    secrets = BASE / "secrets.env"
    if secrets.exists():
        pending = [k for k in ["GEMINI_API_KEY", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"]
                   if f"{k}=REPLACE_WITH" in secrets.read_text(encoding="utf-8")]
        if pending:
            print(f"[TODO] fill secrets: {', '.join(pending)} (values never printed)")
        else:
            print("[ OK ] secrets placeholders replaced")
    srv = BASE / "servers.json"
    if srv.exists():
        try:
            got = set(json.loads(srv.read_text(encoding="utf-8")).get("mcpServers", {}))
            print(f"[{' OK ' if got == set(NAMES) else 'WARN'}] servers.json: {sorted(got)}")
        except Exception as e:
            print(f"[WARN] servers.json invalid: {e}")


def check_agents():
    heading("Agent MCP config")
    for label, path, key in AGENTS:
        if not path.exists():
            print(f"[MISS] {label}: {path}")
            continue
        try:
            cfg = json.loads(path.read_text(encoding="utf-8") or "{}")
            got = set(cfg.get(key, {}))
        except Exception as e:
            print(f"[WARN] {label}: {e}")
            continue
        missing = [n for n in NAMES if n not in got]
        print(f"[{' OK ' if not missing else 'WARN'}] {label}: missing {missing or 'none'}")
    codex = HOME / ".codex/config.toml"
    if tomllib and codex.exists():
        try:
            got = set(tomllib.loads(codex.read_text(encoding="utf-8")).get("mcp_servers", {}))
            missing = [n for n in NAMES if n not in got]
            print(f"[{' OK ' if not missing else 'WARN'}] Codex: missing {missing or 'none'}")
        except Exception as e:
            print(f"[WARN] Codex: {e}")


def check_skills():
    heading("Companion skills")
    required = {"colab-operator", "gws-drive", "gws-gmail"}
    for d in SKILL_DIRS:
        if not d.exists():
            print(f"[MISS] {d}")
            continue
        names = {n for n in os.listdir(d) if (d / n).is_dir()}
        missing = sorted(required - names)
        print(f"[{' OK ' if not missing else 'WARN'}] {d.name}: {len(names)} skills, missing {missing or 'none'}")


def check_auth():
    heading("Auth status (read-only)")
    gcloud = shutil.which("gcloud") or next(
        (str(p) for p in [Path("/opt/homebrew/share/google-cloud-sdk/bin/gcloud")] if p.exists()), None)
    if gcloud:
        try:
            out = subprocess.run([gcloud, "auth", "list", "--format=value(account)"],
                                 capture_output=True, text=True, timeout=10)
            accounts = [a for a in out.stdout.strip().splitlines() if a]
            print(f"[{' OK ' if accounts else 'TODO'}] gcloud: {accounts or 'not logged in (run gcloud auth login)'}")
        except Exception as e:
            print(f"[WARN] gcloud: {e}")
    else:
        print("[MISS] gcloud: install with `brew install --cask google-cloud-sdk`")
    for name, cmd in [("gws", ["gws", "auth", "status"]), ("gflow", ["gflow", "auth", "status"])]:
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            lines = (out.stdout + out.stderr).strip().splitlines()
            print(f"[INFO] {name}: {lines[0][:160] if lines else 'no output'}")
        except FileNotFoundError:
            print(f"[MISS] {name}: command not found")
        except subprocess.TimeoutExpired:
            print(f"[WARN] {name}: timeout")
        except Exception as e:
            print(f"[WARN] {name}: {e}")


def main():
    print("Google Agent Stack health check")
    check_bins()
    check_stack()
    check_agents()
    check_skills()
    check_auth()
    heading("Next")
    print("1. Fill ~/.config/google-agent-stack/secrets.env")
    print("2. Browser auth: gws auth login / gflow auth login / colab usage")
    print("3. Re-run sync.py only when server definitions change; otherwise restart agents")


if __name__ == "__main__":
    main()
