"""Local browser interface for the proof-over-tests experiment."""
import argparse
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json
from pathlib import Path
from threading import Lock, Thread
import webbrowser

from portable_runner import run_verification

ROOT = Path(__file__).resolve().parent
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/reference.js": ("reference.js", "text/javascript; charset=utf-8"),
}
LOCK = Lock()
STATE = {"status": "idle", "done": 0, "total": 0, "message": "Ready to verify.",
         "rows": None, "finished": None, "error": None}


def progress(done, total, message, row):
    with LOCK:
        STATE.update(done=done, total=total, message=message)


def worker():
    try:
        rows = run_verification(progress)
        with LOCK:
            STATE.update(status="complete", rows=rows, done=len(rows), total=len(rows),
                         message="Both suites checked every mutation.",
                         finished=datetime.now(timezone.utc).isoformat(), error=None)
    except Exception as exc:
        with LOCK:
            STATE.update(status="error", error=str(exc),
                         message="Verification could not finish.")


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, content_type, payload):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'self'; script-src 'self'; "
                         "connect-src 'self'; img-src 'self' data:; object-src 'none'; "
                         "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def json(self, code, data):
        self.reply(code, "application/json; charset=utf-8",
                   json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def allowed_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def do_GET(self):
        if not self.allowed_host():
            self.json(403, {"error": "Use the local dashboard URL."})
        elif self.path == "/api/state":
            with LOCK:
                snapshot = STATE.copy()
            self.json(200, snapshot)
        elif self.path in ASSETS:
            filename, content_type = ASSETS[self.path]
            self.reply(200, content_type, (ROOT / "dashboard" / filename).read_bytes())
        else:
            self.json(404, {"error": "Not found."})

    def do_POST(self):
        origin = f"http://127.0.0.1:{self.server.server_port}"
        if not self.allowed_host() or self.headers.get("Origin") != origin:
            self.json(403, {"error": "Only the local dashboard can start a run."})
            return
        if self.path != "/api/run":
            self.json(404, {"error": "Not found."})
            return
        if self.headers.get("Content-Length", "0") != "0":
            self.json(400, {"error": "The run endpoint does not accept input."})
            return
        with LOCK:
            busy = STATE["status"] == "running"
            if not busy:
                STATE.update(status="running", done=0, total=0, error=None,
                             message="Starting verification…")
        if busy:
            self.json(409, {"error": "A verification run is already active."})
            return
        Thread(target=worker, daemon=True).start()
        self.json(202, {"status": "running"})

    def log_message(self, fmt, *args):
        if self.path != "/api/state":
            super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0, help="Local port (default: choose a free port)")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"Proof Over Tests is ready at {url}", flush=True)
        print("Keep this window open while using the dashboard. Close it to stop.", flush=True)
        if not args.no_browser:
            if not webbrowser.open(url):
                print("Open the URL above in your browser.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
