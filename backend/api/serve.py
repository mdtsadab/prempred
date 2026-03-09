from __future__ import annotations

from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import time

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
RESULTS_FILE = BASE_DIR / "results_2025_26.json"


class PredictorHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        if path.startswith("/static/"):
            return str(STATIC_DIR / path.removeprefix("/static/"))
        if path in {"/results_2025_26.json", "/backend/api/results_2025_26.json"}:
            return str(RESULTS_FILE)
        return super().translate_path(path)

    def _send_json(self, payload: dict | list, code: int = 200) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def _serve_dashboard(self) -> None:
        html_path = STATIC_DIR / "index.html"
        if not html_path.exists():
            self.send_error(HTTPStatus.NOT_FOUND, "Dashboard not found")
            return
        content = html_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _stream_results(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()

        last_mtime = 0.0
        while True:
            if RESULTS_FILE.exists():
                mtime = RESULTS_FILE.stat().st_mtime
                if mtime != last_mtime:
                    last_mtime = mtime
                    payload = RESULTS_FILE.read_text(encoding="utf-8")
                    self.wfile.write(f"data: {payload}\n\n".encode("utf-8"))
                    self.wfile.flush()
            time.sleep(2)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/":
            self._send_json(
                {
                    "status": "ok",
                    "dashboard": "/dashboard",
                    "predict": "/predict/2025-26",
                    "stream": "/stream/2025-26",
                }
            )
            return

        if self.path == "/dashboard":
            self._serve_dashboard()
            return

        if self.path == "/predict/2025-26":
            if RESULTS_FILE.exists():
                self._send_json(json.loads(RESULTS_FILE.read_text(encoding="utf-8")))
            else:
                self._send_json({"error": "results file missing"}, code=404)
            return

        if self.path == "/stream/2025-26":
            try:
                self._stream_results()
            except (BrokenPipeError, ConnectionResetError):
                pass
            return

        return super().do_GET()


def run() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", 8000), PredictorHandler)
    print("Serving Predictor on http://127.0.0.1:8000/dashboard")
    server.serve_forever()


if __name__ == "__main__":
    run()
