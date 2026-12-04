"""Hand-curated rows from official pages (single organizations, statewide lines).

Each row in curated/services.csv must carry its own source_url and checked_on date, and be
re-checked by a person; the validator warns when checked_on is older than 180 days.
"""
from __future__ import annotations

import csv
import json

from lib.common import ROOT, clean, norm_county, norm_phone, norm_url, norm_zip, stable_id
from lib.schema import make_record, prog

SOURCE = {
    "id": "curated",
    "name": "Hand-curated rows (see data/services/curated/services.csv)",
    "publisher": "Each row cites its own official page",
    "url": "data/services/curated/services.csv",
    "landing_url": "curated/services.csv",
    "license": "Facts from each row's source page",
    "terms_note": "Only names, phones, addresses and URLs (facts) are copied; each row links to its source.",
    "refresh": "Manual. Re-check rows older than 180 days.",
    "checked_on": "2026-12-04",
    "check_notes": "Statewide lines and nonprofit / mutual aid sites without an open dataset. Each row was read on "
                   "the organization's own page on its checked_on date; see SOURCES.md for the per-row checks.",
    "status": "PASS",
}
CSV = ROOT / "curated" / "services.csv"


def fetch(raw_dir):
    pass  # nothing to download


def normalize(raw_dir):
    out = []
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not clean(r.get("name")):
                continue
            split = lambda s: [x.strip() for x in (s or "").split(";") if x.strip()]  # noqa: E731
            programs = []
            for p in split(r.get("programs")):
                pid, _, rel = p.partition(":")
                programs.append(prog(pid.strip(), (rel or "delivers").strip()))
            out.append(make_record(
                id=stable_id(SOURCE["id"], r.get("name"), r.get("phone")),
                name=clean(r["name"]),
                org=clean(r.get("org")),
                sector=clean(r.get("sector")),
                service_tags=split(r.get("service_tags")),
                programs=programs,
                address=clean(r.get("address")), city=clean(r.get("city")),
                zip=norm_zip(r.get("zip")), county=norm_county(r.get("county")),
                service_area=split(r.get("service_area")),
                phone=norm_phone(r.get("phone")), url=norm_url(r.get("url")),
                languages=split(r.get("languages")),
                modality=split(r.get("modality")),
                fit_tags=split(r.get("fit_tags")),
                culturally_specific_for=split(r.get("culturally_specific_for")),
                access_mode=clean(r.get("access_mode")),
                cost=clean(r.get("cost")),
                id_required=clean(r.get("id_required")),
                waitlist_status=clean(r.get("waitlist_status")),
                hours=clean(r.get("hours")),
                eligibility_notes=clean(r.get("eligibility_notes")),
                attributes=json.loads(r["attributes"]) if clean(r.get("attributes")) else {},
                community_feedback=clean(r.get("community_feedback")),
                source_id=SOURCE["id"],
                source_name="Hand-checked entry from " + clean(r["source_url"]),
                source_publisher=clean(r.get("publisher")) or clean(r.get("org")),
                source_url=clean(r["source_url"]),
                retrieved_at=clean(r["checked_on"]),
                license=clean(r.get("license")) or SOURCE["license"],
            ))
    return out
