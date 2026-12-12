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
SUBPROCESS_TIMEOUT = 120


def run_health():
    p = subprocess.run([sys.executable, str(DOCTOR)], capture_output=True, text=True,
                       timeout=SUBPROCESS_TIMEOUT)
    return {"returncode": p.returncode, "output": (p.stdout + p.stderr).strip()}


def run_credits():
    try:
        p = subprocess.run(["gflow", "credits", "user"], capture_output=True, text=True,
                           timeout=30)
        lines = [l for l in (p.stdout + p.stderr).strip().splitlines() if not l.startswith("{")]
        return {"returncode": p.returncode, "output": "\n".join(lines).strip()}
    except FileNotFoundError:
        return {"returncode": 127, "output": "gflow not installed"}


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
        elif path == "/api/credits":
            try:
                body = json.dumps(run_credits(), ensure_ascii=False).encode()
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
