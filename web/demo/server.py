#!/usr/bin/env python3
"""Demo server: appointment transcript -> confirmed intake -> eligibility -> top 3 sites -> follow-ups.

    python3 web/demo/server.py                 # http://localhost:8765
    python3 web/demo/server.py --port 9000
    python3 web/demo/server.py --follow-main   # also pull new data from origin/main every 10 minutes
    DEMO_PASSWORD=... python3 web/demo/server.py --host 0.0.0.0   # hosted: ask visitors for a password

The server restarts itself when the services database, the recommender, the engine or the demo's own code
changes on disk, so it always serves the data in the checkout. --follow-main keeps the checkout current: it
fast-forwards to origin/main only (never merges, never touches local edits; if that fails it logs and waits).

Stdlib only. Live extraction also needs `pip install anthropic` and `ant auth login` (or ANTHROPIC_API_KEY),
or `pip install openai` and OPENAI_API_KEY;
without them the bundled synthetic transcripts use their saved extractions.
"""
from __future__ import annotations

import argparse
import base64
import hmac
import json
import os
import subprocess
import sys
import threading
import time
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
ROOT = HERE.parents[1]
# What the demo reads: a change to any of these restarts the server so it serves the new version.
WATCH = [ROOT / "data" / "services" / "out", ROOT / "data" / "services" / "recommend.py", ROOT / "data" / "services" / "lib",
         ROOT / "evals" / "persona_experiment" / "v3", HERE]


def git(*args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):  # hosted copies may have no git
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def data_version() -> dict:
    """The commit the services database comes from, shown in the page header."""
    out = git("log", "-1", "--format=%h|%cs", "--", "data/services/out/services.json").split("|")
    stamp = HERE / "data_version.json"  # written by deploy_vercel.sh, where the hosted copy has no git
    if not out[0] and stamp.is_file():
        d = json.loads(stamp.read_text())
        return dict(d, services=len(P.SERVICES))
    return {"commit": out[0] if out[0] else None, "date": out[1] if len(out) > 1 else None,
            "services": len(P.SERVICES), "head": git("rev-parse", "--short", "HEAD") or None}


DATA = data_version()


def _stamp() -> float:
    newest = 0.0
    for p in WATCH:
        files = [p] if p.is_file() else [f for f in p.glob("*") if f.suffix in (".py", ".json")]
        for f in files:
            try:
                newest = max(newest, f.stat().st_mtime)
            except OSError:
                pass
    return newest


def _watch(follow_main: bool, every: int) -> None:
    """Restart on change; with follow_main, fast-forward the checkout to origin/main first."""
    seen, last_pull = _stamp(), 0.0
    while True:
        time.sleep(5)
        if follow_main and time.time() - last_pull >= every:
            last_pull = time.time()
            git("fetch", "--quiet", "origin", "main")  # offline: nothing new, try again next time
            behind = git("rev-list", "--count", "HEAD..origin/main")
            if behind and behind != "0":
                r = subprocess.run(["git", "-C", str(ROOT), "merge", "--ff-only", "--quiet", "origin/main"],
                                   capture_output=True, text=True)
                print(f"[data] {'pulled ' + behind + ' new commits from main' if r.returncode == 0 else 'could not fast-forward to main: ' + (r.stderr.strip().splitlines() or ['?'])[-1]}", flush=True)
        if _stamp() != seen:
            time.sleep(1)  # let a pull or a save finish writing
            print("[data] files changed: restarting to load them", flush=True)
            os.execv(sys.executable, [sys.executable, str(HERE / "server.py"), *sys.argv[1:]])


def live_available() -> bool:
    return X.PROVIDER is not None


def place_payload(path: str) -> dict:
    """Live Google rating and reviews for one recommended site, fetched here so the key never reaches the
    browser. {} when there is no counted match, no key or no network (the page then shows nothing)."""
    sid = (parse_qs(urlsplit(path).query).get("service_id") or [""])[0]
    if not sid:
        return {}
    if sid not in G.counted_place_ids():
        return {"status": "no_match"}   # no checked Google listing for this place
    if not os.environ.get("GOOGLE_PLACES_API_KEY", "").strip():
        return {"status": "no_key"}
    g = G.place_summary(sid)
    return dict(g, status="ok") if g else {"status": "unreachable"}


# Hosted copies: set DEMO_PASSWORD so only people with the password can use it (and spend the API keys).
# The browser asks once; any username works. /api/status stays open for the host's health check.
PASSWORD = os.environ.get("DEMO_PASSWORD", "").strip()


class H(BaseHTTPRequestHandler):
    def _authed(self) -> bool:
        if not PASSWORD or self.path == "/api/status":
            return True
        h = self.headers.get("Authorization", "")
        try:
            given = base64.b64decode(h[6:]).decode().split(":", 1)[1] if h.startswith("Basic ") else ""
        except Exception:
            given = ""
        if hmac.compare_digest(given.encode(), PASSWORD.encode()):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Easel demo"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self._authed():
            return
        if self.path in ("/", "/index.html"):
            return self._send(200, (STATIC / "index.html").read_bytes(), "text/html")
        if self.path.startswith("/brand/"):  # logo images only; the name must be a plain file in static/brand
            name = self.path[len("/brand/"):]
            f = STATIC / "brand" / name
            types = {".png": "image/png", ".svg": "image/svg+xml"}
            if f.suffix in types and "/" not in name and ".." not in name and f.is_file():
                return self._send(200, f.read_bytes(), types[f.suffix])
            return self._send(404, {"error": "not found"})
        if self.path == "/api/samples":
            return self._send(200, [{k: s[k] for k in ("id", "label", "place", "transcript", "visit_date", "staff_role", "saved")} for s in X.PICKS])
        if self.path == "/api/fields":
            return self._send(200, F.catalog())
        if self.path.startswith("/api/place?"):
            return self._send(200, place_payload(self.path))
        if self.path == "/api/status":
            return self._send(200, {"live": live_available(), "model": X.MODEL, "provider": X.PROVIDER, "data": DATA})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self._authed():
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            if self.path == "/api/extract":
                return self._send(200, X.extract(body["transcript"], body.get("visit_date") or "", body.get("mode", "auto")))
            if self.path == "/api/plan":
                plan = P.run(body["fields"], body.get("visit_date"))
                if body.get("ask_later"):  # "Ask at follow-up" nudges go first in the follow-up questions
                    plan["follow_up_questions"] = N.saved_questions(body["ask_later"], body["fields"], plan["follow_up_questions"])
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
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT") or 8765))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--follow-main", action="store_true", help="fast-forward to origin/main every --every seconds")
    ap.add_argument("--every", type=int, default=600)
    a = ap.parse_args()
    threading.Thread(target=_watch, args=(a.follow_main, a.every), daemon=True).start()
    print(f"Demo on http://{a.host}:{a.port}  (live extraction: {'on' if live_available() else 'off, saved samples only'}; "
          f"data {DATA['commit']} from {DATA['date']}, {DATA['services']} services{'; following main' if a.follow_main else ''})", flush=True)
    ThreadingHTTPServer((a.host, a.port), H).serve_forever()


if __name__ == "__main__":
    main()
