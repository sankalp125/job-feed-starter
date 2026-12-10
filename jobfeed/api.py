"""Local search API. Run with: python -m jobfeed.api"""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search


DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def create_server(host="127.0.0.1", port=8000, data_path=DEFAULT_DATA):
    """Load the dataset once and create an HTTP server without starting it."""
    jobs = load(data_path)

    class JobsHandler(BaseHTTPRequestHandler):
        def send_json(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            request = urlsplit(self.path)
            if request.path != "/jobs":
                self.send_json(404, {"error": "Not found"})
                return
            params = parse_qs(request.query, keep_blank_values=True)
            fresher_only = params.get("fresher_only", ["true"])[0].casefold()
            if fresher_only not in ("true", "false"):
                self.send_json(400, {"error": "fresher_only must be true or false"})
                return
            results = search(
                jobs,
                city=params.get("city", [None])[0],
                role_contains=params.get("q", [None])[0],
                fresher_only=fresher_only == "true",
            )
            self.send_json(200, results)

    return ThreadingHTTPServer((host, port), JobsHandler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    args = parser.parse_args()
    with create_server(args.host, args.port, args.data) as server:
        print(f"Job API: http://{args.host}:{server.server_port}/jobs", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
