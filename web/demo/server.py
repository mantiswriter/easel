#!/usr/bin/env python3
"""Demo server: appointment transcript -> confirmed intake -> eligibility -> top 3 sites -> follow-ups.

    python3 web/demo/server.py            # http://localhost:8765
    python3 web/demo/server.py --port 9000

Stdlib only. Live extraction also needs `pip install anthropic` and `ant auth login` (or ANTHROPIC_API_KEY);
without them the bundled synthetic transcripts use their saved extractions.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract as X  # noqa: E402
import google_places as G  # noqa: E402
import fields as F  # noqa: E402
import nudges as N  # noqa: E402
import pipeline as P  # noqa: E402
import summary as SUM  # noqa: E402

STATIC = HERE / "static"


def live_available() -> bool:
    return importlib.util.find_spec("anthropic") is not None and (
        bool(os.environ.get("ANTHROPIC_API_KEY")) or (Path.home() / ".config" / "anthropic").exists())


def place_payload(path: str) -> dict:
    """Live Google rating and reviews for one recommended site, fetched here so the key never reaches the
    browser. {} when there is no counted match, no key or no network (the page then shows nothing)."""
    sid = (parse_qs(urlsplit(path).query).get("service_id") or [""])[0]
    return (G.place_summary(sid) or {}) if sid else {}


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (STATIC / "index.html").read_bytes(), "text/html")
        if self.path == "/api/samples":
            return self._send(200, [{k: s[k] for k in ("id", "place", "transcript", "visit_date")} for s in X.SAMPLES])
        if self.path == "/api/fields":
            return self._send(200, F.catalog())
        if self.path.startswith("/api/place?"):
            return self._send(200, place_payload(self.path))
        if self.path == "/api/status":
            return self._send(200, {"live": live_available(), "model": X.MODEL})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if self.path == "/api/extract":
                return self._send(200, X.extract(body["transcript"], body.get("visit_date") or "", body.get("mode", "auto")))
            if self.path == "/api/plan":
                plan = P.run(body["fields"], body.get("visit_date"))
                if body.get("ask_later"):  # "Ask at follow-up" nudges become dated tasks
                    plan["follow_ups"] = sorted(plan["follow_ups"] + N.follow_up_tasks(
                        plan, body["ask_later"], plan["visit_date"], body["fields"]), key=lambda x: (x["date"], x["kind"] != "referral"))
                return self._send(200, plan)
            if self.path == "/api/review":
                # Confirm step: key-question nudges (counts from the same plan the engine makes) + visit summary.
                fields, tx = body["fields"], body["transcript"].replace("\r\n", "\n")
                values = {f: v.get("value") for f, v in fields.items()}
                plan = P.run({f: v for f, v in values.items() if v}, body.get("visit_date"))
                return self._send(200, {"nudges": N.gaps(values, tx, plan), "summary": SUM.build(fields, tx)})
            self._send(404, {"error": "not found"})
        except LookupError as e:
            self._send(400, {"error": str(e)})
        except Exception as e:  # demo server: show the error in the page
            traceback.print_exc()
            self._send(500, {"error": f"{type(e).__name__}: {e}"})

    def log_message(self, fmt, *args):
        sys.stderr.write("%s\n" % (fmt % args))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args()
    print(f"Demo on http://{a.host}:{a.port}  (live extraction: {'on' if live_available() else 'off, saved samples only'})")
    ThreadingHTTPServer((a.host, a.port), H).serve_forever()


if __name__ == "__main__":
    main()
