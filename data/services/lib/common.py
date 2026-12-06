"""Shared helpers for the WA local services builder. Standard library only."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # data/services
RAW_DIR = ROOT / "raw"                                 # gitignored download cache
OUT_DIR = ROOT / "out"

USER_AGENT = "eligibility-navigator-data-builder/0.1 (open-source hackathon project)"

WA_COUNTIES = [
    "Adams", "Asotin", "Benton", "Chelan", "Clallam", "Clark", "Columbia", "Cowlitz",
    "Douglas", "Ferry", "Franklin", "Garfield", "Grant", "Grays Harbor", "Island",
    "Jefferson", "King", "Kitsap", "Kittitas", "Klickitat", "Lewis", "Lincoln", "Mason",
    "Okanogan", "Pacific", "Pend Oreille", "Pierce", "San Juan", "Skagit", "Skamania",
    "Snohomish", "Spokane", "Stevens", "Thurston", "Wahkiakum", "Walla Walla", "Whatcom",
    "Whitman", "Yakima",
]
_COUNTY_LOOKUP = {c.lower(): c for c in WA_COUNTIES}
_COUNTY_LOOKUP["pend orielle"] = "Pend Oreille"   # common misspelling in state lists

# Rough WA bounding box, padded slightly.
WA_BBOX = {"lat_min": 45.50, "lat_max": 49.05, "lon_min": -124.90, "lon_max": -116.85}


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def today() -> str:
    return dt.date.today().isoformat()


# ----------------------------------------------------------------- fetching
def http_get(url: str, *, retries: int = 3, timeout: int = 60) -> bytes:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - report the last error
            last = e
            time.sleep(2 ** attempt)
    raise RuntimeError(f"GET failed after {retries} tries: {url}: {last}")


def http_get_json(url: str, **kw):
    return json.loads(http_get(url, **kw).decode("utf-8"))


def save_raw(source_id: str, filename: str, data: bytes, url: str) -> Path:
    """Write a raw download plus a small provenance file next to it."""
    d = RAW_DIR / source_id
    d.mkdir(parents=True, exist_ok=True)
    p = d / filename
    p.write_bytes(data)
    meta = {
        "url": url,
        "retrieved_at": now_iso(),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }
    (d / (filename + ".meta.json")).write_text(json.dumps(meta, indent=2))
    return p


def read_raw(raw_dir: Path, source_id: str, filename: str):
    """Return (bytes, meta) for a cached raw file; meta is {} if missing."""
    p = raw_dir / source_id / filename
    if not p.exists():
        raise FileNotFoundError(f"{p} not found. Run with --fetch first (on a machine that can reach the source).")
    m = p.with_name(filename + ".meta.json")
    meta = json.loads(m.read_text()) if m.exists() else {}
    return p.read_bytes(), meta


# ---------------------------------------------------------------- normalize
_WS = re.compile(r"\s+")
_ZW = re.compile("[​‌‍﻿\xa0]")


def clean(s) -> str | None:
    if s is None:
        return None
    s = _ZW.sub(" ", str(s))
    s = _WS.sub(" ", s).strip()
    return s or None


ROLE_MAILBOX_WORDS = ("info", "intake", "contact", "office", "help", "hello", "admin", "support", "service", "referral",
                      "frontdesk", "reception", "general", "inquir", "question", "team", "program", "clinic", "vita",
                      "tax", "wic", "food", "pantry", "appointment", "schedul", "enroll", "family", "families", "parent",
                      "outreach", "volunteer", "community", "resource", "assist", "care", "health", "member", "client")
_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def is_org_mailbox(addr) -> bool:
    """True for a role mailbox (info@, intake@, wic@...). Anything else may be a person's address and is refused:
    we never store a named person's email."""
    a = (addr or "").strip().lower()
    if not _EMAIL.match(a):
        return False
    local = a.split("@")[0]
    return any(w in local for w in ROLE_MAILBOX_WORDS)


def norm_phone(s) -> str | None:
    """Format the first US phone number found as (XXX) XXX-XXXX; keep extension."""
    if s is None:
        return None
    s = str(s)
    m = re.search(r"(?:\+?1[\s.-]?)?\(?(\d{3})\)?[\s.-]*(\d{3})[\s.-]*(\d{4})(?:\s*(?:x|ext\.?)\s*(\d+))?", s)
    if not m:
        digits = re.sub(r"\D", "", s)
        if len(digits) == 11 and digits.startswith("1"):
            digits = digits[1:]
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        return None
    out = f"({m.group(1)}) {m.group(2)}-{m.group(3)}"
    if m.group(4):
        out += f" x{m.group(4)}"
    return out


def norm_zip(s) -> str | None:
    if s is None:
        return None
    m = re.match(r"\s*(\d{5})", str(s))
    return m.group(1) if m else None


def norm_url(s) -> str | None:
    s = clean(s)
    if not s or s.lower() in ("n/a", "none", "null"):
        return None
    if not re.match(r"^https?://", s, re.I):
        s = "https://" + s.lstrip("/")
    if not re.match(r"^https?://[^/\s]+\.[^/\s]+", s, re.I):
        return None  # e.g. bare "https://"
    return s


def norm_county(s) -> str | None:
    s = clean(s)
    if not s:
        return None
    s = re.sub(r"\s+county$", "", s, flags=re.I).strip()
    return _COUNTY_LOOKUP.get(s.lower())


def to_float(s) -> float | None:
    try:
        f = float(s)
        return f if f == f else None  # drop NaN
    except (TypeError, ValueError):
        return None


def title_case(s) -> str | None:
    """Turn ALL CAPS source text into Title Case; leave mixed case alone."""
    s = clean(s)
    if s and s.isupper():
        s = re.sub(r"(?<![\w'’])([a-z])", lambda m: m.group(1).upper(), s.lower())  # '7TH ST' -> '7th St'
        s = re.sub(r"\b(Ne|Nw|Se|Sw|Po|Wa|Llc|Ymca|Ywca|Mlk|Chc|Hd)\b", lambda m: m.group(1).upper(), s)
    return s


def stable_id(source_id: str, *parts) -> str:
    key = "|".join((clean(p) or "").lower() for p in parts)
    return f"{source_id}:{hashlib.sha1(key.encode()).hexdigest()[:12]}"


def epoch_ms_to_date(ms) -> str | None:
    try:
        return dt.datetime.fromtimestamp(int(ms) / 1000, dt.timezone.utc).date().isoformat()
    except (TypeError, ValueError, OSError):
        return None


def qs(params: dict) -> str:
    return urllib.parse.urlencode(params)


def review_links(name, city=None, state="WA") -> dict:
    """Search links where people can read public reviews. We store links only, never review content."""
    if not name:
        return {}
    q = " ".join(x for x in (name, city, state) if x)
    enc = urllib.parse.quote_plus
    return {
        "google_maps": "https://www.google.com/maps/search/?api=1&query=" + enc(q),
        "yelp": "https://www.yelp.com/search?find_desc=" + enc(name) + "&find_loc=" + enc(", ".join(x for x in (city, state) if x)),
        "reddit": "https://www.reddit.com/search/?q=" + enc('"' + name + '"' + (" " + city if city else "")),
    }
