#!/usr/bin/env python3
"""Bootstrap or repair the Google Agent Stack on the current machine.

Run `python3 scripts/install.py --check` for a read-only preflight, then
`python3 scripts/install.py` to install packages, generate the canonical
configuration, install companion skills, and sync every agent.
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()
BASE = HOME / ".config/google-agent-stack"
BIN = BASE / "bin"
SKILL_DIR = Path(__file__).resolve().parent.parent
CHECK_ONLY = "--check" in sys.argv

SECRET_KEYS = ["GEMINI_API_KEY", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"]
AGENT_SKILL_DIRS = [
    HOME / ".claude/skills",
    HOME / ".gemini/skills",
    HOME / ".codex/skills",
    HOME / ".cursor/skills",
    HOME / ".vscode/skills",
    HOME / ".workbuddy/skills",
]


def q(value):
    return shlex.quote(str(value))


def tool(name, fallback):
    return shutil.which(name) or str(HOME / ".local/bin" / name) if name != "npm" else (shutil.which("npm") or "npm")


def report(label, ok=True):
    print(f"[{' OK ' if ok else 'MISS'}] {label}")


def ensure_config():
    print("\n== Canonical config ==")
    BASE.mkdir(parents=True, exist_ok=True)
    BIN.mkdir(parents=True, exist_ok=True)

    secrets = BASE / "secrets.env"
    if CHECK_ONLY:
        report(f"secrets.env {secrets}", secrets.exists())
        report(f"servers.json {BASE / 'servers.json'}", (BASE / "servers.json").exists())
        return

    if not secrets.exists():
        secrets.write_text("".join(f"{k}=REPLACE_WITH_{k}\n" for k in SECRET_KEYS), encoding="utf-8")
        os.chmod(secrets, 0o600)
        print(f"CREATED {secrets} (fill in your own values; never commit it)")

    uvx = tool("uvx", "uvx")
    gflow = tool("gflow", "gflow")
    gws_mcp = shutil.which("google-workspace-mcp")
    if not gws_mcp:
        try:
            prefix = subprocess.check_output(
                ["npm", "config", "get", "prefix"], text=True, timeout=10
            ).strip()
            gws_mcp = str(Path(prefix) / "bin" / "google-workspace-mcp")
        except Exception:
            gws_mcp = str(HOME / ".npm-global/bin/google-workspace-mcp")

    wrappers = {
        "colab-mcp": f'#!/bin/sh\nexec {q(uvx)} git+https://github.com/googlecolab/colab-mcp "$@"\n',
        "gflow-mcp": f'#!/bin/sh\nexec {q(gflow)} mcp run --no-spend "$@"\n',
        "gemini-mcp": (
            "#!/bin/sh\nset -a\n"
            f". {q(secrets)}\nset +a\n"
            f'exec {q(uvx)} --from git+https://github.com/azmym/gemini-mcp gemini-mcp "$@"\n'
        ),
        "google-workspace-mcp": (
            "#!/bin/sh\nset -a\n"
            f". {q(secrets)}\nset +a\n"
            f'exec {q(gws_mcp)} "$@"\n'
        ),
    }
    for name, body in wrappers.items():
        p = BIN / name
        p.write_text(body, encoding="utf-8")
        os.chmod(p, 0o700)
        print(f"CREATED {p}")

    servers = {
        "mcpServers": {
            name: {"command": str(BIN / name), "args": []}
            for name in ["colab-mcp", "gflow-cli", "gemini", "google-workspace"]
        }
    }
    servers["mcpServers"]["gflow-cli"]["command"] = str(BIN / "gflow-mcp")
    servers["mcpServers"]["gemini"]["command"] = str(BIN / "gemini-mcp")
    servers["mcpServers"]["google-workspace"]["command"] = str(BIN / "google-workspace-mcp")
    (BASE / "servers.json").write_text(json.dumps(servers, indent=2) + "\n", encoding="utf-8")
    print(f"CREATED {BASE / 'servers.json'}")

    sync_target = BASE / "sync.py"
    if not sync_target.exists():
        shutil.copy2(SKILL_DIR / "scripts/sync.py", sync_target)
        os.chmod(sync_target, 0o700)
        print(f"CREATED {sync_target}")


def install_packages():
    print("\n== Packages ==")
    if CHECK_ONLY:
        report("gcloud (brew install --cask google-cloud-sdk)", shutil.which("gcloud") is not None)
    elif not shutil.which("gcloud"):
        print("RUN brew install --cask google-cloud-sdk")
        subprocess.run(["brew", "install", "--cask", "google-cloud-sdk"], text=True)
    commands = [
        ["uv", "tool", "install", "google-colab-cli"],
        ["uv", "tool", "install", "gflow-cli"],
        ["npm", "install", "-g", "@googleworkspace/cli", "@aaronsb/google-workspace-mcp"],
        ["uv", "tool", "run", "--from", "gflow-cli", "playwright", "install", "chromium"],
    ]
    for cmd in commands:
        if CHECK_ONLY:
            report(" ".join(cmd), shutil.which(cmd[0]) is not None)
            continue
        print("RUN", " ".join(cmd))
        p = subprocess.run(cmd, text=True, capture_output=True)
        if p.returncode != 0:
            print((p.stderr or p.stdout).strip()[-500:])


def install_companion_skills():
    print("\n== Companion skills ==")
    for d in AGENT_SKILL_DIRS:
        if CHECK_ONLY:
            report(str(d), d.exists())
        else:
            d.mkdir(parents=True, exist_ok=True)
    if CHECK_ONLY:
        print("[CHECK] clones googlecolab/google-colab-cli and googleworkspace/cli for skills")
        return
    with tempfile.TemporaryDirectory(prefix="google-agent-stack-") as tmp:
        tmp = Path(tmp)
        sources = []
        for name, url in [("colab", "https://github.com/googlecolab/google-colab-cli.git"),
                          ("gws", "https://github.com/googleworkspace/cli.git")]:
            dest = tmp / name
            p = subprocess.run(["git", "clone", "--depth", "1", url, str(dest)],
                               text=True, capture_output=True)
            if p.returncode != 0:
                print(f"[WARN] clone failed: {url}")
                continue
            if name == "colab":
                sources.append(dest / "skills/colab-operator")
            else:
                sources.extend(sorted(x for x in (dest / "skills").iterdir() if x.is_dir()))
        for d in AGENT_SKILL_DIRS:
            added = 0
            for src in sources:
                dst = d / src.name
                if dst.exists():
                    continue
                shutil.copytree(src, dst)
                added += 1
            print(f"[ OK ] {d}: +{added}")


def sync_agents():
    print("\n== Agent sync ==")
    script = BASE / "sync.py"
    if CHECK_ONLY:
        report(str(script), script.exists())
        return
    if not script.exists():
        print("[WARN] sync.py missing; skipped")
        return
    p = subprocess.run([sys.executable, str(script)], text=True, capture_output=True)
    print((p.stdout or p.stderr).strip())
    if p.returncode != 0:
        print("[WARN] sync failed")


def main():
    print("Google Agent Stack bootstrap" + (" (check only)" if CHECK_ONLY else ""))
    install_packages()
    ensure_config()
    install_companion_skills()
    sync_agents()
    print("\nDone. Remaining: gcloud auth login (user), create project + enable APIs,")
    print("fill ~/.config/google-agent-stack/secrets.env, complete browser auth, restart agents.")
    print("OAuth client creation and API keys are done by the user in the browser, never by scripts.")


if __name__ == "__main__":
    main()
