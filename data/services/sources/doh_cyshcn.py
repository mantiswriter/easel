"""DOH Children and Youth with Special Health Care Needs (CYSHCN): local agency coordinators, one per county.

The list (DOH 970-141, November 2026) is a PDF. Python's standard library cannot read PDF text, so it is transcribed
into curated/doh_cyshcn.csv (agency, counties, office address, main phone, the list's own services note). Coordinator
names and emails are left out. Counties the list marks "Not Providing CYSHCN Services" (Adams, Cowlitz, Lewis) are
not imported.
"""
from __future__ import annotations

import csv

from lib.common import ROOT, clean, norm_county, norm_phone, norm_zip, stable_id
from lib.schema import make_record, prog

PDF = "https://doh.wa.gov/sites/default/files/2022-02/970-141-CoordinatorList.pdf"
SOURCE = {
    "id": "doh_cyshcn",
    "name": "CYSHCN Local Agency Coordinators and Support Staff Services List (DOH 970-141)",
    "publisher": "WA State Department of Health (DOH)",
    "url": PDF,
    "landing_url": "https://doh.wa.gov/you-and-your-family/family-and-community-health/children-and-youth-special-health-care-needs",
    "license": "Public state publication (facts: agency, address, phone). Attribute DOH.",
    "terms_note": "Public PDF published by DOH for families and providers to find their local coordinator; we copy agency "
                  "contact facts only, no personal names or emails.",
    "refresh": "Header dated November 2026 (sha256 d969897f2576fc84...). DOH updates it a few times a year.",
    "checked_on": "2026-12-05",
    "check_notes": "37 county entries; 34 agencies imported (Benton-Franklin and Chelan-Douglas cover two counties each). "
                   "Adams, Cowlitz and Lewis say 'Not Providing CYSHCN Services' and are left out. The list's symbol for "
                   "'provides care coordination directly' does not survive text extraction, so it is not recorded.",
    "status": "PASS",
}
CSV = ROOT / "curated" / "doh_cyshcn.csv"
NOTE = ("Local CYSHCN coordinator at the health department: helps families of children and youth with special health "
        "care needs (chronic physical, developmental, behavioral or emotional conditions) find and coordinate care and "
        "local resources. Call to ask about care coordination.")


def fetch(raw_dir):
    pass  # transcribed list; see module docstring


def normalize(raw_dir):
    out = []
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            agency = clean(r["agency"])
            counties = [c for c in (norm_county(x) for x in r["counties"].split(";")) if c]
            note = NOTE + (f" {clean(r['services_note'])}" if clean(r.get("services_note")) else "")
            out.append(make_record(
                id=stable_id(SOURCE["id"], agency),
                name=f"{agency} - Children with Special Health Care Needs program",
                org=agency, sector="government",
                service_tags=["resource_navigation"],
                programs=[prog("cyshcn", "delivers")],
                address=clean(r["address"]), city=clean(r["city"]), zip=norm_zip(r.get("zip")),
                county=counties[0] if len(counties) == 1 else None, service_area=counties,
                phone=norm_phone(r["phone"]), url=PDF,
                eligibility_notes=note + f" Serves {', '.join(counties)} {'county' if len(counties) == 1 else 'counties'}.",
                attributes={"doh_list": "970-141 November 2026"},
                source_id=SOURCE["id"], source_url=PDF,
                retrieved_at="2026-12-05T00:00:00+00:00", license=SOURCE["license"],
            ))
    return out
