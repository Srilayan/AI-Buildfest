"""Serve the GuardHire AI landing page with a live ML analysis API."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from analyzer import analyze_posting

BASE_DIR = Path(__file__).resolve().parent
LANDING_DIR = BASE_DIR / "landing"
MAX_BODY_BYTES = 512 * 1024


class GuardHireHandler(SimpleHTTPRequestHandler):
    """Serve static landing assets and expose /api/health and /api/analyze."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(LANDING_DIR), **kwargs)

    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/health":
            self._send_json(200, {"status": "ok", "engine": "python-ml"})
            return
        super().do_GET()

    def do_POST(self) -> None:
        if self.path != "/api/analyze":
            self._send_json(404, {"error": "Endpoint not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "Invalid Content-Length header"})
            return

        if length <= 0 or length > MAX_BODY_BYTES:
            self._send_json(400, {"error": "Request body empty or exceeds 512 KB"})
            return

        raw_body = self.rfile.read(length)
        try:
            data = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid JSON payload"})
            return

        text = str(data.get("text", "")).strip()
        if not text:
            self._send_json(400, {"error": "Job posting text is required"})
            return

        result = analyze_posting(text)
        response = {
            "risk_score": float(result["risk_score"]),
            "ml_confidence": float(result["ml_confidence"]),
            "risk_level": result["risk_level"],
            "triggered_flags": result["triggered_flags"],
            "ml_keywords": result["ml_keywords"],
            "engine": "python-ml",
        }
        self._send_json(200, response)


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    server = ThreadingHTTPServer((host, port), GuardHireHandler)
    print(f"GuardHire AI web server running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
