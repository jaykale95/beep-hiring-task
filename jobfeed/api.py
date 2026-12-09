"""Minimal standard-library HTTP API: GET /jobs?city=Pune&q=analyst."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from .feed import load, search

DATA = Path(__file__).resolve().parents[1] / "data" / "jobs.json"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self.send_error(404)
            return
        params = parse_qs(parsed.query)
        jobs = search(load(DATA),
                      city=(params.get("city") or [None])[0],
                      role_contains=(params.get("q") or [None])[0],
                      fresher_only=(params.get("fresher_only", ["true"])[0].lower() != "false")
                      )
        body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def main():
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()

if __name__ == "__main__":
    main()
