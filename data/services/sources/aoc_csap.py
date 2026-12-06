"""Community Sexual Assault Programs (CSAPs) by county, from Appendix A of the Washington Courts' Sexual Violence
Bench Guide for Judicial Officers (2024). The appendix is a PDF, so it is transcribed into curated/aoc_csap.csv.
Hotline and office phones and the program website only; no addresses."""
from __future__ import annotations

import csv

from lib.common import ROOT, clean, norm_county, norm_phone, norm_url, stable_id
from lib.schema import make_record

PDF = "https://www.courts.wa.gov/content/manuals/SexualOffense/CHAPTER_1_Appendix_A_CSAP_Information_2024.pdf"
SOURCE = {
    "id": "aoc_csap",
    "name": "Washington Community Sexual Assault Programs by County (Sexual Violence Bench Guide, Appendix A)",
    "publisher": "Washington Courts (Administrative Office of the Courts), Sexual Violence Bench Guide for Judicial Officers",
    "url": PDF,
    "landing_url": "https://www.courts.wa.gov/",
    "license": "Public state court publication (facts: program names, counties, phones, websites). Attribute Washington Courts.",
    "terms_note": "Public PDF; we copy program names, counties served, hotline/office phones and websites.",
    "refresh": "2024 edition; the list was compiled from WCSAP's county directory, visited October 4, 2024. Re-check "
               "when a new bench guide edition is posted.",
    "checked_on": "2026-12-05",
    "check_notes": "Tribal programs (Jamestown S'Klallam, Cowlitz Indian Tribe, Tulalip, Kalispel, Sauk-Suiattle, Lummi) are "
                   "left out (a state list, not the tribes' own pages). Oasis Youth Center and Pizza Klatch (youth programs with no stated age range) are "
                   "left out. The Skamania program's listed website is a WCSAP page and wcsap.org now serves unrelated "
                   "content, so no website is kept for it. Attorney General's office: CSAPs serve every county and offer "
                   "free, confidential advocacy.",
    "status": "PASS",
}
CSV = ROOT / "curated" / "aoc_csap.csv"


def fetch(raw_dir):
    pass  # transcribed; see module docstring


def normalize(raw_dir):
    out = []
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            counties = [c for c in (norm_county(x) for x in r["counties"].split(";")) if c]
            hotline, office = norm_phone(r["hotline"]), norm_phone(r["office"])
            notes = "Community sexual assault program: advocacy and support for survivors and their families."
            if hotline:
                notes += f" 24-hour hotline: {hotline}."
            if office and office != hotline:
                notes += f" Office: {office}."
            if clean(r.get("note")):
                notes += " " + clean(r["note"])
            name = clean(r["name"])
            out.append(make_record(
                id=stable_id(SOURCE["id"], name), name=name, service_tags=["sexual_assault"],
                county=counties[0] if len(counties) == 1 else None, service_area=counties,
                phone=hotline or office, url=norm_url(r["url"]) or PDF,
                modality=["phone"] if hotline else [],
                eligibility_notes=notes,
                attributes={"hotline": hotline, "office_phone": office},
                source_id=SOURCE["id"], source_url=PDF, retrieved_at="2026-12-05T00:00:00+00:00",
                license=SOURCE["license"],
            ))
    return out
