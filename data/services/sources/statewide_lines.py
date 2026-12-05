"""Statewide phone lines for needs with no local site: paid leave (ESD) and Lifeline phone/internet discounts (USAC)."""
from __future__ import annotations

import csv

from lib.common import ROOT, clean, norm_phone, norm_url, stable_id
from lib.schema import make_record, prog

SOURCE = {
    "id": "statewide_lines",
    "name": "Statewide program lines (see data/services/manual/statewide_lines.csv)",
    "publisher": "Each row cites its own official page",
    "url": "data/services/manual/statewide_lines.csv",
    "landing_url": "manual/statewide_lines.csv",
    "license": "Facts from each row's official page",
    "terms_note": "Only names, phones, hours and URLs (facts) are copied; each row links to its source.",
    "refresh": "Manual. Re-check rows older than 180 days.",
    "checked_on": "2026-12-05",
    "check_notes": "Paid Family and Medical Leave: paidleave.wa.gov/get-help (phone, hours). Lifeline: lifelinesupport.org/get-help "
                   "(phone, hours, English/Spanish) and fcc.gov/lifeline-consumer (eligibility, $9.25 / $34.25 Tribal, one per "
                   "household).",
    "status": "PASS",
}
CSV = ROOT / "manual" / "statewide_lines.csv"


def fetch(raw_dir):
    pass


def normalize(raw_dir):
    out = []
    split = lambda s: [x.strip() for x in (s or "").split(";") if x.strip()]  # noqa: E731
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            progs = [prog(*p.split(":")) for p in split(r["programs"])]
            out.append(make_record(
                id=stable_id(SOURCE["id"], r["name"]), name=clean(r["name"]), org=clean(r["org"]), sector="government",
                service_tags=split(r["service_tags"]), programs=progs, service_area=["statewide"],
                phone=norm_phone(r["phone"]), url=norm_url(r["url"]), hours=clean(r["hours"]),
                languages=split(r["languages"]), modality=split(r["modality"]), cost="free",
                eligibility_notes=clean(r["eligibility_notes"]),
                source_id=SOURCE["id"], source_name="Hand-checked entry from " + clean(r["source_url"]),
                source_publisher=clean(r["org"]), source_url=clean(r["source_url"]),
                retrieved_at=clean(r["checked_on"]), license=SOURCE["license"],
            ))
    return out
