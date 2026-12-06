"""Vercel entry point: serves the whole demo (web/demo/server.py) as one Python function.
Copied to api/index.py by deploy_vercel.sh; Vercel's Python runtime runs the `handler` class."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web" / "demo"))
from server import H  # noqa: E402


class handler(H):  # Vercel looks for a top-level class named `handler`
    pass
