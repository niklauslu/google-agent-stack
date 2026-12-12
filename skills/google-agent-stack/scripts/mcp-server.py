#!/usr/bin/env python3
"""Google Agent Stack MCP server (stdio, zero-dependency).

Implements a minimal MCP stdio server (newline-delimited JSON-RPC) exposing
read-only toolchain tools. Write actions (install, sync, secrets, billing) are
deliberately NOT exposed — those run through the skill workflows where the
agent can show intent and the user keeps control.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # skills/google-agent-stack
DOCTOR = ROOT / "scripts" / "doctor.py"
PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "gas_doctor",
        "description": (
            "Run the Google Agent Stack read-only health check: installed binaries, "
            "canonical config, per-agent MCP coverage, secrets placeholders, auth status. "
            "Always run this before installing, repairing or using the toolchain."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "gas_credits",
        "description": (
            "Read the Google Flow (gflow-cli) credit balance and account for the "
            "currently signed-in profile. Use before any Flow image/video generation "
            "to tell the user what will be consumed."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "gas_auth_status",
        "description": (
            "Check auth status of gws and gflow CLI profiles (signed-in account, "
            "cookies present). Read-only."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]


def tool_gas_doctor(_args):
    p = subprocess.run([sys.executable, str(DOCTOR)], capture_output=True, text=True, timeout=120)
    return {"content": [{"type": "text", "text": (p.stdout + p.stderr).strip()}]}


def tool_gas_credits(_args):
    try:
        p = subprocess.run(["gflow", "credits", "user"], capture_output=True, text=True, timeout=30)
        out = "\n".join(l for l in (p.stdout + p.stderr).splitlines() if not l.startswith("{"))
        return {"content": [{"type": "text", "text": out.strip()}]}
    except FileNotFoundError:
        return {"content": [{"type": "text", "text": "gflow not installed"}]}


def tool_gas_auth_status(_args):
    lines = []
    for name in ("gws", "gflow"):
        if not shutil.which(name):
            lines.append(f"{name}: not installed")
            continue
        p = subprocess.run([name, "auth", "status"], capture_output=True, text=True, timeout=60)
        out = (p.stdout + p.stderr).strip()
        interesting = [l for l in out.splitlines()
                       if not l.startswith("{") and any(k in l for k in
                       ("profile", "account", "cookies_present", "verified", "signed"))]
        lines.append(f"{name}: " + (" | ".join(interesting[:4]) or out.splitlines()[0] if out else "no output"))
    return {"content": [{"type": "text", "text": "\n".join(lines)}]}


HANDLERS = {"gas_doctor": tool_gas_doctor, "gas_credits": tool_gas_credits,
            "gas_auth_status": tool_gas_auth_status}


def reply(msg_id, result=None, error=None):
    resp = {"jsonrpc": "2.0", "id": msg_id}
    if error is not None:
        resp["error"] = error
    else:
        resp["result"] = result
    sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(req):
    method = req.get("method", "")
    msg_id = req.get("id")
    if method == "initialize":
        reply(msg_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "google-agent-stack", "version": "0.2.0"},
        })
    elif method == "ping":
        reply(msg_id, {})
    elif method == "tools/list":
        reply(msg_id, {"tools": TOOLS})
    elif method == "tools/call":
        name = (req.get("params") or {}).get("name", "")
        handler = HANDLERS.get(name)
        if not handler:
            reply(msg_id, error={"code": -32602, "message": f"unknown tool: {name}"})
            return
        try:
            reply(msg_id, handler((req.get("params") or {}).get("arguments") or {}))
        except Exception as e:
            reply(msg_id, {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True})
    elif msg_id is not None:
        reply(msg_id, error={"code": -32601, "message": f"method not found: {method}"})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        handle(req)


if __name__ == "__main__":
    main()
