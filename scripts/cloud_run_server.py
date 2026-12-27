"""Cloud Run entry point for HD Research Hub.

Single process that serves both the static site (chat.html, index.html,
shared.*, etc.) and the agentic chatbot API at /api/chat. Same code paths
as the Vercel deployment — just hosted on Google Cloud Run so the request
path stays inside Google's network (which is closer to Gemma 4 on AI
Studio than Vercel's edge is).

Binds on 0.0.0.0:$PORT (Cloud Run sets PORT). Defaults to 8080.
"""

from __future__ import annotations

import importlib
import mimetypes
import os
import sys
from http.server import HTTPServer, ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit


REPO = Path(__file__).resolve().parent.parent
os.chdir(REPO)
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "api"))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # public_assets, when imported by tests
from public_assets import is_public_path

# Force the AI Studio backend on Cloud Run.
os.environ.setdefault("HD_LLM_BACKEND", "aistudio")

# Import the Vercel handler — a BaseHTTPRequestHandler subclass we re-use.
chat_module = importlib.import_module("api.chat")
ChatHandler = chat_module.handler



class CombinedHandler(BaseHTTPRequestHandler):
    """Routes / to chat.html, /api/chat to the Vercel handler, other GETs to
    files under the repo root."""

    server_version = "HDResearchHub/1.0"
    # Prevent Slowloris-style stalled requests from holding worker threads indefinitely.
    timeout = 30

    def do_OPTIONS(self):
        if self.path.startswith("/api/chat"):
            return self._proxy_to_chat("OPTIONS")
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_POST(self):
        if self.path.startswith("/api/chat"):
            return self._proxy_to_chat("POST")
        self.send_response(404); self.end_headers()

    def do_GET(self):
        if self.path.startswith("/api/chat"):
            self.send_response(405); self.end_headers(); return
        if self.path == "/healthz":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
            return
        path = self.path.split("?")[0]
        if path in ("/", ""):
            path = "/index.html"
        local = (REPO / path.lstrip("/")).resolve()
        # Block traversal outside the repo
        if not local.is_relative_to(REPO.resolve()):
            self.send_response(403); self.end_headers(); return
        # Serve only what the Vercel build publishes (scripts/public_assets.py).
        try:
            public = is_public_path(REPO, local.relative_to(REPO))
        except ValueError:
            public = False
        if not public:
            self.send_response(404); self.end_headers(); return
        if not local.is_file():
            self.send_response(404); self.end_headers()
            self.wfile.write(b"not found"); return
        ctype, _ = mimetypes.guess_type(local.name)
        ctype = ctype or "application/octet-stream"
        data = local.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Security-Policy", "frame-ancestors 'self'")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        # Static assets get short cache; HTML stays no-store for fast iteration.
        if local.suffix in {".css", ".js", ".png", ".jpg", ".webp", ".svg"}:
            self.send_header("Cache-Control", "public, max-age=300")
        else:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _proxy_to_chat(self, method: str):
        handler = _DelegatingChatHandler(
            self.rfile, self.wfile, self.headers, self.path,
            self.command, self.client_address,
        )
        if method == "POST":
            handler.do_POST()
        else:
            handler.do_OPTIONS()

    def log_request(self, code="-", size="-"):
        # Query values can contain private research or medical details. The
        # standard formatter also includes the unsanitized request line.
        path = urlsplit(self.path).path
        sys.stderr.write(f"{self.command} {path} -> {code} {size}\n")

    def log_message(self, fmt, *args):
        # BaseHTTPRequestHandler may pass a raw request line to this hook on
        # protocol errors; never forward its arguments to shared logs.
        sys.stderr.write("HTTP request error\n")


class _DelegatingChatHandler(ChatHandler):
    """Re-use api/chat.handler logic with our active socket. We bypass
    BaseHTTPRequestHandler.__init__ because we already own the connection."""

    def __init__(self, rfile, wfile, headers, path, command, client_address):
        self.rfile = rfile
        self.wfile = wfile
        self.headers = headers
        self.path = path
        self.command = command
        self.request_version = "HTTP/1.1"
        self.requestline = f"{command} {path} HTTP/1.1"
        self.client_address = client_address

    def log_request(self, code="-", size="-"): pass
    def log_message(self, fmt, *args): pass


def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    # ThreadingHTTPServer so a slow Gemma 4 request doesn't block other clients.
    server = ThreadingHTTPServer(("0.0.0.0", port), CombinedHandler)
    print(f"HD Research Hub listening on 0.0.0.0:{port} "
          f"(HD_LLM_BACKEND={os.environ.get('HD_LLM_BACKEND')}, "
          f"HD_AISTUDIO_MODEL={os.environ.get('HD_AISTUDIO_MODEL', '<default>')})")
    server.serve_forever()


if __name__ == "__main__":
    main()
