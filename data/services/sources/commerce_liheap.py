"""LIHEAP energy assistance agencies, one record per agency office, by county served.

County -> agency comes from WA Commerce's current LIHEAP page. Phone, hours and rules come from each agency's
own energy assistance page (read 2026-12-05), and where the agency page gives none, from Commerce's LIHEAP
agency contact tool. The rows are recorded by hand in manual/commerce_liheap.csv because both Commerce pages
are built by script and the agency pages are free text.
"""
from __future__ import annotations

import csv

from lib.common import ROOT, clean, norm_phone, norm_url, norm_zip, stable_id
from lib.schema import make_record, prog

PAGE = "https://www.commerce.wa.gov/community-opportunities/liheap/"
SOURCE = {
    "id": "commerce_liheap",
    "name": "LIHEAP energy assistance agencies by county (WA Commerce list, checked on each agency's page)",
    "publisher": "WA Department of Commerce; each local agency",
    "url": "data/services/manual/commerce_liheap.csv",
    "landing_url": PAGE,
    "license": "Public state web page and agency pages (facts: agency names, phones, addresses, hours). Attribute WA Commerce.",
    "terms_note": "No terms of use on the Commerce page (footer: (c) 2026 WA Department of Commerce, privacy policy only). "
                  "We copy facts only and link each row to the agency's own page.",
    "refresh": "Commerce page last updated 2026-11-18; agency pages read 2026-12-05. Re-check each heating season (October).",
    "checked_on": "2026-12-05",
    "check_notes": "Commerce table: 46 county/agency rows covering all 39 counties. 3 rows are weatherization only (King County "
                   "Housing Authority, Seattle Office of Housing, Housing Authority of Skagit County: their pages offer no bill "
                   "help) and are left out. Commerce labels Clark 'Olympic Community Action Programs' but links to Clark County's "
                   "page, which names Clark Public Utilities; we follow the county page. Phones missing from 4 agency pages "
                   "(OlyCAP, YVFWC, and addresses for several) are taken from Commerce's LIHEAP agency contact tool "
                   "(fortress.wa.gov/com/liheappublic); its free-text notes are often years old and are NOT copied. Hours are "
                   "kept only when the agency's own current page states them.",
    "status": "PASS",
}
CSV = ROOT / "manual" / "commerce_liheap.csv"


def fetch(raw_dir):
    pass  # recorded by hand; nothing to download


def normalize(raw_dir):
    out = []
    split = lambda s: [x.strip() for x in (s or "").split(";") if x.strip()]  # noqa: E731
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            area = split(r["service_area"])
            out.append(make_record(
                id=stable_id(SOURCE["id"], r["name"]),
                name=clean(r["name"]), org=clean(r["org"]),
                service_tags=["energy_assistance"],
                programs=[prog("liheap", "delivers")],
                address=clean(r["address"]), city=clean(r["city"]), zip=norm_zip(r["zip"]),
                county=area[0] if len(area) == 1 else None, service_area=area,
                phone=norm_phone(r["phone"]), url=norm_url(r["url"]),
                hours=clean(r["hours"]), modality=split(r["modality"]),
                eligibility_notes=" ".join(x for x in (clean(r["eligibility_notes"]), clean(r["note"])) if x),
                waitlist_status=clean(r["waitlist_status"]),
                attributes={"phone_source": clean(r["phone_source"])},
                source_id=SOURCE["id"], source_name=SOURCE["name"], source_publisher=clean(r["org"]),
                source_url=clean(r["url"]), retrieved_at=clean(r["checked_on"]), license=SOURCE["license"],
            ))
    return out
