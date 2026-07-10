"""
api.py — Simple HTTP API server wrapping the AI Agent classifier.

Provides a POST /api/chat endpoint and a GET /api/health endpoint.
Uses only the Python standard library — no dependencies required.
"""

from __future__ import annotations

import json
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import NoReturn

from dotenv import load_dotenv

from app.classifier import handle

# Load environment variables from .env (if present)
load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

HOST = "0.0.0.0"
PORT = 8001

# Allow requests from the Vite dev server origin(s)
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
]


# ---------------------------------------------------------------------------
# Request handler
# ---------------------------------------------------------------------------

class ChatHandler(BaseHTTPRequestHandler):
    """HTTP handler that serves the chat API."""

    def _send_cors_headers(self) -> None:
        origin = self.headers.get("Origin", "")
        if origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")

    def _send_json(
        self,
        status: int,
        data: dict,
    ) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> str:
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return ""
        return self.rfile.read(length).decode("utf-8")

    # ---- HTTP methods ----

    def do_OPTIONS(self) -> None:
        """Handle CORS preflight."""
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/api/health":
            self._send_json(200, {"status": "ok"})
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        if self.path != "/api/chat":
            self._send_json(404, {"error": "Not found"})
            return

        try:
            body = self._read_body()
            payload = json.loads(body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "Invalid JSON body"})
            return

        message = payload.get("message", "")
        messages = payload.get("messages", [])
        image = payload.get("image", None)
        model = payload.get("model", "groq-llama")

        if not message and not image:
            self._send_json(400, {"error": "Message or image is required"})
            return

        if not message or not message.strip():
            message = "[Image attached]"

        try:
            response = handle(message.strip(), model_id=model, messages=messages, image=image)
            self._send_json(200, {"response": response})
        except Exception as exc:
            self._send_json(500, {"error": "Internal server error", "detail": str(exc)})

    # Silence default logging
    def log_message(self, format: str, *args: object) -> None:
        if "/api/health" not in str(args):
            super().log_message(format, *args)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Start the HTTP API server."""
    server = HTTPServer((HOST, PORT), ChatHandler)
    print(f"✨  AI Agent API server running on http://{HOST}:{PORT}")
    print(f"📡  POST /api/chat  —  send a message")
    print(f"💚  GET  /api/health —  health check")
    print(f"🔧  Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋  Server stopped.")
        server.server_close()
        sys.exit(0)


if __name__ == "__main__":
    main()
