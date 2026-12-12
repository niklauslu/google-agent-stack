#!/usr/bin/env python3
"""Local console server for Google Agent Stack.

Serves the console page plus read-only JSON endpoints backed by the real
scripts on this machine. Write actions (secrets, sync) are NOT exposed here —
those stay with the skill workflows and the user's own hands.

Usage: python3 console.py [--port 7788]
"""
import argparse
import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # skills/google-agent-stack
CONSOLE_DIR = ROOT / "console"
DOCTOR = ROOT / "scripts" / "doctor.py"
SECRETS = Path.home() / ".config" / "google-agent-stack" / "secrets.env"
SECRET_FIELDS = ["GEMINI_API_KEY", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"]
SUBPROCESS_TIMEOUT = 120


def run_secrets():
    """Read-only field status: which secret fields are filled. Never returns values."""
    status = {name: False for name in SECRET_FIELDS}
    try:
        text = SECRETS.read_text()
    except OSError:
        return {"path": str(SECRETS), "exists": False, "fields": status,
                "filled": 0, "total": len(SECRET_FIELDS)}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("export "):
            line = line[len("export "):].strip()
        m = line.split("=", 1)
        if len(m) != 2 or m[0] not in status:
            continue
        val = m[1].strip().strip('"').strip("'")
        status[m[0]] = bool(val)
    return {"path": str(SECRETS), "exists": True, "fields": status,
            "filled": sum(status.values()), "total": len(SECRET_FIELDS)}


def run_health():
    p = subprocess.run([sys.executable, str(DOCTOR)], capture_output=True, text=True,
                       timeout=SUBPROCESS_TIMEOUT)
    return {"returncode": p.returncode, "output": (p.stdout + p.stderr).strip()}


def run_status():
    """Structured toolchain status from doctor.py --json."""
    p = subprocess.run([sys.executable, str(DOCTOR), "--json"], capture_output=True, text=True,
                       timeout=SUBPROCESS_TIMEOUT)
    try:
        return {"returncode": p.returncode, "data": json.loads(p.stdout.strip())}
    except json.JSONDecodeError:
        return {"returncode": 1, "error": (p.stderr or p.stdout).strip()[-300:]}


def run_credits():
    try:
        p = subprocess.run(["gflow", "credits", "user"], capture_output=True, text=True,
                           timeout=30)
        lines = [l for l in (p.stdout + p.stderr).strip().splitlines() if not l.startswith("{")]
        return {"returncode": p.returncode, "output": "\n".join(lines).strip()}
    except FileNotFoundError:
        return {"returncode": 127, "output": "gflow not installed"}


def run_auth():
    """Read-only auth self-check for gws / gflow / colab. No values returned."""
    out = {}

    def _run(argv, timeout):
        try:
            p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
            return (p.stdout + p.stderr).strip()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return ""

    gws_out = _run(["gws", "auth", "status"], 30)
    out["gws"] = ("auth_method" in gws_out and "oauth2" in gws_out)

    gflow_out = _run(["gflow", "auth", "status"], 30)
    out["gflow"] = ("cookies_present: True" in gflow_out)

    colab_out = _run(["colab", "whoami"], 30)
    email = ""
    for line in colab_out.splitlines():
        if line.lower().startswith("email:"):
            email = line.split(":", 1)[1].strip()
    out["colab"] = bool("@" in email)
    out["email"] = email if out["colab"] else ""
    return out


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/health":
            try:
                body = json.dumps(run_health(), ensure_ascii=False).encode()
            except subprocess.TimeoutExpired:
                body = json.dumps({"error": "doctor.py timed out"}, ensure_ascii=False).encode()
            self._send(200, body)
        elif path == "/api/status":
            try:
                body = json.dumps(run_status(), ensure_ascii=False).encode()
            except subprocess.TimeoutExpired:
                body = json.dumps({"error": "doctor.py timed out"}, ensure_ascii=False).encode()
            self._send(200, body)
        elif path == "/api/credits":
            try:
                body = json.dumps(run_credits(), ensure_ascii=False).encode()
            except Exception as e:
                body = json.dumps({"error": str(e)}, ensure_ascii=False).encode()
            self._send(200, body)
        elif path == "/api/secrets":
            self._send(200, json.dumps(run_secrets(), ensure_ascii=False).encode())
        elif path == "/api/auth":
            try:
                body = json.dumps(run_auth(), ensure_ascii=False).encode()
            except Exception as e:
                body = json.dumps({"error": str(e)}, ensure_ascii=False).encode()
            self._send(200, body)
        elif path in ("/", "/index.html"):
            page = CONSOLE_DIR / "index.html"
            if page.exists():
                self._send(200, page.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(404, b"console page missing")
        else:
            self._send(404, b"not found")

    def log_message(self, fmt, *args):
        print(fmt % args)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=7788)
    args = ap.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Google Agent Stack console: http://127.0.0.1:{args.port}  (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
