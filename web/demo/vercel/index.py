"""Vercel entry point: serves the whole demo (web/demo/server.py) as one Python function.
Copied to api/index.py by deploy_vercel.sh; Vercel's Python runtime runs the `handler` class.
vercel.json rewrites every URL to /api/index?__p=<original path>; this puts the original path back."""
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web" / "demo"))
from server import H  # noqa: E402


class handler(H):  # Vercel looks for a top-level class named `handler`
    def _restore_path(self):
        q = parse_qsl(urlsplit(self.path).query, keep_blank_values=True)
        orig = [v for k, v in q if k == "__p"]
        if orig:
            rest = [(k, v) for k, v in q if k != "__p"]
            self.path = "/" + orig[0].lstrip("/") + ("?" + urlencode(rest) if rest else "")

    def do_GET(self):
        self._restore_path()
        super().do_GET()

    def do_POST(self):
        self._restore_path()
        super().do_POST()
