"""Advanced Calculus Calculator — stdlib HTTP server + SymPy solver.
Run:  python3 app.py   then open http://localhost:8765
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from solver import solve

HTML = (Path(__file__).parent / "index.html").read_text(encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = HTML.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/solve":
            self.send_response(404); self.end_headers(); return
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        try:
            out = {"ok": True, **solve(data.get("mode", "integral"), data.get("expr", ""),
                                       data.get("lower", ""), data.get("upper", ""))}
        except Exception as exc:  # friendly error to UI
            out = {"ok": False, "error": str(exc)}
        body = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Calculus Calculator → http://localhost:8765")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
