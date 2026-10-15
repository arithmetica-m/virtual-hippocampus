"""
A small local web server for the memory panel app. Nothing leaves this computer.

    python app/server.py              # then open http://localhost:8765
    python app/server.py --port 9000
"""
from __future__ import annotations

import json
import mimetypes
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import MemoryApp  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "static")
DATA = os.environ.get("MEMORY_APP_DATA", os.path.join(HERE, "..", "data", "app"))
APP = MemoryApp(DATA)
LOCK = threading.Lock()          # one request at a time may read or change the model


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, kind: str):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json")

    def _file(self, folder: str, name: str):
        path = os.path.normpath(os.path.join(folder, name))
        if not path.startswith(os.path.normpath(folder)) or not os.path.isfile(path):
            return self._json({"error": "not found"}, 404)
        with open(path, "rb") as f:
            self._send(200, f.read(), mimetypes.guess_type(path)[0] or "application/octet-stream")

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            return self._file(STATIC, "index.html")
        if p.startswith("/static/"):
            return self._file(STATIC, p[len("/static/"):])
        if p.startswith("/media/"):
            return self._file(APP.media, p[len("/media/"):])
        if p == "/api/today":
            with LOCK:
                return self._json(APP.today())
        if p == "/api/family":
            with LOCK:
                return self._json(APP.family())
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(n) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "bad request"}, 400)
        p = self.path
        with LOCK:
            return self._post(p, data)

    def _post(self, p, data):
        try:
            if p == "/api/answer":
                APP.answer(int(data["memory"]), bool(data["familiar"]))
                return self._json({"ok": True})
            if p == "/api/memory":
                missing = [k for k in ("title",) if not str(data.get(k, "")).strip()]
                if data.get("kind") == "event" and not data.get("date"):
                    missing.append("date")
                if data.get("kind") != "event" and not str(data.get("year", "")).strip():
                    missing.append("year")
                if missing:
                    return self._json({"error": "missing: " + ", ".join(missing)}, 400)
                return self._json({"id": APP.add_memory(data)})
            if p == "/api/visit":
                if not data.get("date") or not str(data.get("who", "")).strip():
                    return self._json({"error": "missing: date, who"}, 400)
                APP.add_visit(data["date"], data["who"])
                return self._json({"ok": True})
            if p == "/api/person":
                APP.set_person(data.get("name", ""), data.get("place", ""))
                return self._json({"ok": True})
        except (KeyError, ValueError) as e:
            return self._json({"error": str(e)}, 400)
        return self._json({"error": "not found"}, 404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8765
    print(f"Memory panel running at http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
