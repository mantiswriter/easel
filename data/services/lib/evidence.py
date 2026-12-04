"""Evidence-backed characteristics: the "invisible" facts that are hard to find on a website.

Claims live in evidence/characteristics.jsonl, one JSON object per line:

    {"service_id": "...", "field": "cost", "value": "free", "quote": "exact words from the page",
     "url": "https://org.example/page", "confidence": "high|medium|low", "needs_human_review": false,
     "extracted_by": "claude", "extracted_on": "2026-12-04",
     "check": {"quote_found": true, "checked_at": "...", "page_sha256": "...", "robots_ok": true}}

A person or Claude proposes claims from the org's own public pages; evidence/check.py then downloads each
page (honoring robots.txt) and confirms the quote appears verbatim. The build applies a claim only if:
  - check.quote_found is true and robots_ok is true,
  - the URL is on the organization's own site (same host as the row's url or source_url),
  - the value is valid for the field, and confidence is high or medium (low stays pending review).
Applied claims never overwrite a value that came from the source dataset; list fields are merged.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

from lib.taxonomy import ACCESS_MODES, COSTS, FIT_TAGS, MODALITIES

FIELDS = {
    "cost": set(COSTS), "access_mode": set(ACCESS_MODES), "id_required": {"yes", "no"},
    "waitlist_status": {"open", "waitlist", "closed"}, "modality": set(MODALITIES), "fit_tags": set(FIT_TAGS),
    "languages": None, "populations_served": None, "culturally_specific_for": None,
    "eligibility_requirements": None, "hours": None,
}
LIST = {"modality", "fit_tags", "languages", "populations_served", "culturally_specific_for"}
CONF = {"high", "medium", "low"}


def host(u):
    h = (urlparse(u or "").hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            c = json.loads(line)
            c["_line"] = i
            out.append(c)
    return out


def problems(c: dict, rec: dict | None) -> list[str]:
    p = []
    if rec is None:
        p.append("unknown service_id")
    f = c.get("field")
    if f not in FIELDS:
        p.append(f"field {f!r} not allowed")
    elif FIELDS[f] is not None and c.get("value") not in FIELDS[f]:
        p.append(f"value {c.get('value')!r} not allowed for {f}")
    if not (c.get("quote") or "").strip():
        p.append("no quote")
    if c.get("confidence") not in CONF:
        p.append("confidence must be high/medium/low")
    chk = c.get("check") or {}
    if not chk.get("quote_found"):
        p.append("quote not verified on page" if chk else "not checked yet")
    if chk and not chk.get("robots_ok", False):
        p.append("robots.txt disallows")
    if rec is not None and host(c.get("url")) not in {host(rec.get("url")), host(rec.get("source_url"))} - {""}:
        p.append("url is not on the organization's own site")
    return p


def apply(records: list[dict], claims: list[dict]) -> dict:
    """Apply accepted claims in place. Returns a report {accepted, pending, rejected}."""
    by_id = {r["id"]: r for r in records}
    rep = {"accepted": 0, "pending_review": 0, "rejected": []}
    for c in claims:
        rec = by_id.get(c.get("service_id"))
        bad = problems(c, rec)
        if bad:
            rep["rejected"].append({"line": c["_line"], "service_id": c.get("service_id"), "field": c.get("field"),
                                    "why": bad})
            continue
        ev = {"value": c["value"], "quote": c["quote"], "url": c["url"], "confidence": c["confidence"],
              "needs_human_review": bool(c.get("needs_human_review")) or c["confidence"] == "low",
              "checked_at": c["check"].get("checked_at")}
        rec["evidence"].setdefault(c["field"], []).append(ev)
        if c["confidence"] == "low":
            rep["pending_review"] += 1
            continue
        f, v = c["field"], c["value"]
        if f in LIST:
            for x in (v if isinstance(v, list) else [v]):
                if x not in rec[f]:
                    rec[f].append(x)
        elif not rec.get(f):
            rec[f] = v
        rep["accepted"] += 1
    return rep


def strip_applied(rec: dict) -> dict:
    """Undo evidence-applied values on a record from a previous build, so they are re-applied (or not) fresh."""
    rec = dict(rec)
    for f, evs in (rec.get("evidence") or {}).items():
        for ev in evs:
            if ev.get("needs_human_review") and ev.get("confidence") == "low":
                continue
            v = ev["value"]
            if f in LIST and isinstance(rec.get(f), list):
                rec[f] = [x for x in rec[f] if x not in (v if isinstance(v, list) else [v])]
            elif rec.get(f) == v:
                rec[f] = None
    rec["evidence"] = {}
    return rec
