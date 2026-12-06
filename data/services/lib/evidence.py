"""Evidence-backed characteristics: the "invisible" facts that are hard to find on a website.

Claims live in evidence/characteristics.jsonl, one JSON object per line:

    {"service_id": "...", "field": "cost", "value": "free", "quote": "exact words from the page",
     "url": "https://org.example/page", "confidence": "high|medium|low", "needs_human_review": false,
     "extracted_by": "claude", "extracted_on": "2026-12-04",
     "check": {"quote_found": true, "checked_at": "...", "page_sha256": "...", "robots_ok": true}}

A person or Claude proposes claims from the org's own public pages; evidence/check.py then downloads each
page (honoring robots.txt) and confirms the quote appears verbatim. The build applies a claim only if:
  - check.quote_found is true and robots_ok is true,
  - the URL is on the organization's own site: same host as the row's url or source_url, or a host listed for
    the row's org in evidence/org_sites.csv (rows whose dataset url is a state directory, e.g. WIC clinics on
    doh.wa.gov, can then take facts from the operator's own site),
  - the value is valid for the field, and confidence is high or medium (low stays pending review).
Applied claims never overwrite a value that came from the source dataset; list fields are merged.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

from lib.taxonomy import ACCESS_MODES, COSTS, FIT_TAGS, MODALITIES, SERVICE_TAGS

FIELDS = {
    "cost": set(COSTS), "access_mode": set(ACCESS_MODES), "id_required": {"yes", "no"},
    "waitlist_status": {"open", "waitlist", "closed"}, "modality": set(MODALITIES), "fit_tags": set(FIT_TAGS),
    "languages": None, "populations_served": None, "culturally_specific_for": None,
    "eligibility_requirements": None, "hours": None,
    # An organization mailbox (info@, intake@...) shown on the org's own page; never a person's address.
    "email": None,
    # A service the organization says, on its own site, that it offers (one tag per claim). Used where the source
    # list gives only a generic tag, e.g. a community action agency that states it gives rental assistance.
    "service_tags": set(SERVICE_TAGS),
}
LIST = {"service_tags", "modality", "fit_tags", "languages", "populations_served", "culturally_specific_for"}
CONF = {"high", "medium", "low"}


def host(u):
    h = (urlparse(u or "").hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


ORG_SITES_PATH = Path(__file__).resolve().parents[1] / "evidence" / "org_sites.csv"


def load_org_sites(path: Path = ORG_SITES_PATH) -> dict[str, set[str]]:
    """org name (exactly as in the data) -> official hosts, from the reviewed table evidence/org_sites.csv."""
    import csv
    out: dict[str, set[str]] = {}
    if path.exists():
        for r in csv.DictReader(path.open(encoding="utf-8")):
            out.setdefault(r["org"], set()).add(r["host"].lower().removeprefix("www."))
    return out


ORG_SITES = load_org_sites()


def own_hosts(rec: dict) -> set[str]:
    return ({host(rec.get("url")), host(rec.get("source_url"))} | ORG_SITES.get(rec.get("org") or "", set())) - {""}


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
    if c.get("_org_field_not_allowed"):
        p.append(f"field {c.get('field')!r} must be claimed per site, not per org")
    if rec is None:
        p.append("unknown service_id (or no row of that org on the claim's host)")
    f = c.get("field")
    if f not in FIELDS:
        p.append(f"field {f!r} not allowed")
    elif FIELDS[f] is not None and c.get("value") not in FIELDS[f]:
        p.append(f"value {c.get('value')!r} not allowed for {f}")
    if f == "email":
        from lib.common import is_org_mailbox
        if not is_org_mailbox(c.get("value")):
            p.append("email must be an organization mailbox (info@, intake@...), never a person's address")
        elif str(c.get("value")).lower() not in (c.get("quote") or "").lower():
            p.append("email not in the quote")
    if not (c.get("quote") or "").strip():
        p.append("no quote")
    if c.get("confidence") not in CONF:
        p.append("confidence must be high/medium/low")
    chk = c.get("check") or {}
    if not chk.get("quote_found"):
        p.append("quote not verified on page" if chk else "not checked yet")
    if chk and not chk.get("robots_ok", False):
        p.append("robots.txt disallows")
    if rec is not None and host(c.get("url")) not in own_hosts(rec):
        p.append("url is not on the organization's own site")
    return p


ORG_WIDE = {"languages", "populations_served", "culturally_specific_for", "fit_tags", "cost"}


def expand_org_claims(records: list[dict], claims: list[dict]) -> list[dict]:
    """A claim with "org" instead of "service_id" states an organization-wide fact (e.g. "interpreters in 70
    languages at all clinics"). It applies to every row of that org whose own url is on the claim's host.
    Only ORG_WIDE fields may be stated this way; hours or access rules must be claimed per site."""
    out = []
    for c in claims:
        if c.get("service_id") or not c.get("org"):
            out.append(c)
            continue
        if c.get("field") not in ORG_WIDE:
            out.append({**c, "service_id": f"org:{c['org']}", "_org_field_not_allowed": True})
            continue
        targets = [r for r in records if (r.get("org") or r.get("name")) == c["org"]
                   and (host(r.get("url")) == host(c.get("url")) or host(c.get("url")) in ORG_SITES.get(c["org"], set()))]
        if not targets:
            out.append({**c, "service_id": f"org:{c['org']}"})  # rejected below as unknown service_id
        out += [{**c, "service_id": r["id"]} for r in targets]
    return out


def apply(records: list[dict], claims: list[dict]) -> dict:
    """Apply accepted claims in place. Returns a report {accepted, pending, rejected}."""
    by_id = {r["id"]: r for r in records}
    rep = {"accepted": 0, "pending_review": 0, "rejected": []}
    for c in expand_org_claims(records, claims):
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
