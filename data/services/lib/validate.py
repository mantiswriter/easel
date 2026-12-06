"""Validation: required fields, WA-only, vocab checks, dedupe, staleness."""
from __future__ import annotations

import datetime as dt
import re
from collections import Counter, defaultdict

from lib.common import WA_BBOX, WA_COUNTIES, is_org_mailbox
from lib.schema import REQUIRED
from lib.taxonomy import (RETIRED_TAGS, ACCESS_MODES, COSTS, FIT_TAGS, MODALITIES, PROGRAM_IDS, PROGRAM_RELATIONS, SECTORS,
                          SERVICE_TAGS)

STALE_RETRIEVED_DAYS = 30      # re-run fetch at least monthly
STALE_SOURCE_DAYS = 365        # source's own update date
STALE_CURATED_DAYS = 180


def _issue(issues, rec, level, code, msg):
    issues.append({"service_id": rec.get("id"), "source_id": rec.get("source_id"),
                   "level": level, "code": code, "message": msg})


def _date(s):
    if not s:
        return None
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def infer_counties(records):
    """Fill missing county from ZIP using the majority county of other records with that ZIP."""
    votes = defaultdict(Counter)
    for r in records:
        if r["zip"] and r["county"] and not r["county_inferred"]:
            votes[r["zip"]][r["county"]] += 1
    for r in records:
        # A source that left the county blank on purpose (cms_rhc: ZIP spans counties) says why in county_basis.
        if not r["county"] and r["zip"] and votes.get(r["zip"]) and not (r.get("attributes") or {}).get("county_basis"):
            r["county"] = votes[r["zip"]].most_common(1)[0][0]
            r["county_inferred"] = True


def validate(records, today=None):
    """Return (kept_records, issues). Records with any 'error' issue are dropped."""
    today = today or dt.date.today()
    issues, kept, seen_ids, seen_keys = [], [], set(), set()
    for r in records:
        errs_before = sum(1 for i in issues if i["level"] == "error")
        for f in REQUIRED:
            if r.get(f) in (None, "", []):
                _issue(issues, r, "error", "missing_required", f"missing {f}")
        if r.get("state") != "WA":
            _issue(issues, r, "error", "not_wa", f"state={r.get('state')}")
        if r["zip"] and not re.match(r"^9[89]\d{3}$", r["zip"]):
            _issue(issues, r, "error", "zip_not_wa", f"zip {r['zip']} is not a WA ZIP")
        if r["lat"] is not None and r["lon"] is not None:
            if not (WA_BBOX["lat_min"] <= r["lat"] <= WA_BBOX["lat_max"]
                    and WA_BBOX["lon_min"] <= r["lon"] <= WA_BBOX["lon_max"]):
                _issue(issues, r, "error", "coords_outside_wa", f"({r['lat']}, {r['lon']})")
        elif r["address"]:
            _issue(issues, r, "warning", "no_coords", "has an address but no lat/lon")
        if r["county"] and r["county"] not in WA_COUNTIES:
            _issue(issues, r, "error", "bad_county", r["county"])
        for a in r["service_area"]:
            if a != "statewide" and a not in WA_COUNTIES:
                _issue(issues, r, "error", "bad_service_area", a)
        if not r["county"] and not r["service_area"]:
            _issue(issues, r, "warning", "no_county", "no county or service area")
        if not (r["phone"] or r["url"] or r["address"]):
            _issue(issues, r, "error", "no_contact", "no phone, url or address")
        if r.get("email") and not is_org_mailbox(r["email"]):
            _issue(issues, r, "error", "personal_email", "email is not an organization mailbox")
        if r.get("sector") and r["sector"] not in SECTORS:
            _issue(issues, r, "error", "unknown_sector", r["sector"])
        for field, vocab in (("modality", MODALITIES), ("fit_tags", FIT_TAGS)):
            for v in r.get(field) or []:
                if v not in vocab:
                    _issue(issues, r, "error", f"unknown_{field}", v)
        for field, vocab in (("access_mode", ACCESS_MODES), ("cost", COSTS), ("id_required", {"yes", "no"}),
                             ("waitlist_status", {"open", "waitlist", "closed"}), ("accepts_apple_health", {"yes", "no"})):
            if r.get(field) and r[field] not in vocab:
                _issue(issues, r, "error", f"unknown_{field}", r[field])
        if "culturally_specific" in (r.get("fit_tags") or []) and not r.get("culturally_specific_for"):
            _issue(issues, r, "error", "culturally_specific_without_community", "say which community")
        for t in r["service_tags"]:
            if t in RETIRED_TAGS:
                _issue(issues, r, "error", "retired_tag", f"{t}: {RETIRED_TAGS[t]}")
            elif t not in SERVICE_TAGS:
                _issue(issues, r, "error", "unknown_tag", t)
        for p in r["programs"]:
            if p["program_id"] not in PROGRAM_IDS:
                _issue(issues, r, "error", "unknown_program", p["program_id"])
            if p["relation"] not in PROGRAM_RELATIONS:
                _issue(issues, r, "error", "unknown_relation", p["relation"])
        # staleness
        got = _date(r["retrieved_at"])
        limit = STALE_CURATED_DAYS if r["source_id"] == "curated" else STALE_RETRIEVED_DAYS
        if got and (today - got).days > limit:
            _issue(issues, r, "warning", "stale_fetch", f"retrieved {got}, older than {limit} days; re-run fetch")
        upd = _date(r["source_updated_at"])
        if upd and (today - upd).days > STALE_SOURCE_DAYS:
            _issue(issues, r, "warning", "stale_source", f"source says updated {upd}")
        # duplicates within the build
        if r["id"] in seen_ids:
            _issue(issues, r, "error", "duplicate_id", "same id already kept")
        key = (r["source_id"], (r["name"] or "").lower(), (r["address"] or "").lower(), r["zip"], r["county"], r["phone"])
        if key in seen_keys and r["id"] not in seen_ids:
            _issue(issues, r, "error", "duplicate_row", "same name/address as another row from this source")
        if sum(1 for i in issues if i["level"] == "error") == errs_before:
            kept.append(r)
            seen_ids.add(r["id"])
            seen_keys.add(key)
    return kept, issues


_ABBR = {"street": "st", "avenue": "ave", "road": "rd", "boulevard": "blvd", "drive": "dr", "suite": "ste",
         "north": "n", "south": "s", "east": "e", "west": "w", "northeast": "ne", "northwest": "nw",
         "southeast": "se", "southwest": "sw", "place": "pl", "highway": "hwy", "lane": "ln", "court": "ct"}


def _addr_key(a):
    a = re.sub(r"[^a-z0-9 ]", " ", (a or "").lower())
    a = re.split(r"\b(?:ste|suite|unit|bldg|building|room|rm)\b|#", a)[0]
    return " ".join(_ABBR.get(w, w) for w in a.split())


def find_possible_duplicates(records):
    """Pairs across sources at the same street address + ZIP. Not removed: different sources
    usually describe different services at one building (e.g. a WIC clinic inside a health center)."""
    groups = defaultdict(list)
    for r in records:
        if r["address"] and r["zip"]:
            groups[(_addr_key(r["address"]), r["zip"])].append(r)
    pairs = []
    for (addr, z), rs in groups.items():
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                a, b = rs[i], rs[j]
                same_phone = a["phone"] and a["phone"] == b["phone"]
                reason = "same address" + (" and phone" if same_phone else "")
                pairs.append({"service_id_a": a["id"], "service_id_b": b["id"],
                              "same_source": a["source_id"] == b["source_id"], "reason": reason})
    return pairs
