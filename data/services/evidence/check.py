#!/usr/bin/env python3
"""Verify evidence claims: download each claim's page and confirm its quote appears verbatim.

    python3 data/services/evidence/check.py            # check claims not yet checked
    python3 data/services/evidence/check.py --all      # re-check everything

Honors robots.txt with an honest User-Agent, waits 1 s between hosts' requests, and stores only a hash of
each page (pages are not committed). Run it on a machine that can reach the sites. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from lib.common import USER_AGENT as UA, http_get, now_iso  # noqa: E402

CLAIMS = HERE / "characteristics.jsonl"
_DROP = re.compile(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", re.S | re.I)
_TAG = re.compile(r"<[^>]+>")
_TRANS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
                        "\xa0": " ", "​": ""})


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").translate(_TRANS)).strip().lower()


def page_text(raw: bytes) -> str:
    t = raw.decode("utf-8", "replace")
    t = _DROP.sub(" ", t)
    t = _TAG.sub(" ", t)
    return norm(html.unescape(t))


_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def robots_ok(url: str) -> bool:
    u = urlparse(url)
    base = f"{u.scheme}://{u.netloc}"
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.parse(http_get(base + "/robots.txt").decode("utf-8", "replace").splitlines())
        except Exception:
            rp = None  # no robots.txt reachable: allowed
        _robots[base] = rp
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(UA, url)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--file", type=Path, default=CLAIMS)
    a = ap.parse_args(argv)
    claims = [json.loads(x) for x in a.file.read_text(encoding="utf-8").splitlines() if x.strip()]
    pages: dict[str, tuple[str, str] | None] = {}
    n_ok = n_bad = 0
    for c in claims:
        if c.get("check") and not a.all:
            continue
        url = c["url"]
        chk = {"checked_at": now_iso(), "robots_ok": robots_ok(url)}
        if chk["robots_ok"]:
            if url not in pages:
                try:
                    time.sleep(1)
                    raw = http_get(url)
                    pages[url] = (page_text(raw), hashlib.sha256(raw).hexdigest())
                except Exception as e:
                    print(f"  fetch failed {url}: {e}", file=sys.stderr)
                    pages[url] = None
            pg = pages[url]
            chk["fetched"] = pg is not None
            if pg:
                chk["page_sha256"] = pg[1]
                chk["quote_found"] = norm(c["quote"]) in pg[0]
        chk.setdefault("quote_found", False)
        c["check"] = chk
        n_ok += chk["quote_found"]
        n_bad += not chk["quote_found"]
    a.file.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in claims), encoding="utf-8")
    print(f"checked: {n_ok} quotes found, {n_bad} not found or not fetchable")
    return 0


if __name__ == "__main__":
    sys.exit(main())
