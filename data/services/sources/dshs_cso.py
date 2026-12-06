"""DSHS Community Services Offices: apply in person for cash (TANF, Pregnant Women Assistance) and Basic Food."""
from __future__ import annotations

import csv

from lib.common import ROOT, clean, norm_county, norm_phone, norm_zip, stable_id, to_float
from lib.schema import make_record, prog

PAGE = "https://www.dshs.wa.gov/office-locations"
SOURCE = {
    "id": "dshs_cso",
    "name": "DSHS Community Services Office locations",
    "publisher": "WA Department of Social and Health Services",
    "url": "data/services/manual/dshs_cso.csv",
    "landing_url": PAGE,
    "license": "Public state web page (facts: office names, addresses, phone, hours, coordinates). Attribute WA DSHS.",
    "terms_note": "Public office locator; we copy facts only and link to the locator.",
    "refresh": "Read 2026-12-05 from the locator (Service = Community Services Office) and each office's own page.",
    "checked_on": "2026-12-05",
    "check_notes": "62 offices listed. Coordinates and 'Service hours' are taken from each office's own page (the map pins on "
                   "the list page are not in row order). 11 outstations hosted at tribal facilities or the American Indian "
                   "Community Center are left out, since a state list is not the tribe's own page (tribal rule of 2026-12-06). DSHS cash program pages "
                   "say: apply online, by phone at 877-501-2233, or at your local Community Services Office.",
    "status": "PASS",
}
CSV = ROOT / "manual" / "dshs_cso.csv"
ELIG = ("Apply here for cash help (TANF, Pregnant Women Assistance) and Basic Food, or online at washingtonconnection.org "
        "or by phone at 877-501-2233. The application comes in 12 languages.")


def fetch(raw_dir):
    pass  # recorded by hand; nothing to download


def normalize(raw_dir):
    out = []
    with open(CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.append(make_record(
                id=stable_id(SOURCE["id"], r["name"]), name=clean(r["name"]), org="WA DSHS", sector="government",
                service_tags=["benefits_office"],
                programs=[prog("tanf", "delivers"), prog("pregnant_women_assistance", "delivers"),
                          prog("basic_food", "delivers")],
                address=clean(r["address"]), city=clean(r["city"]), zip=norm_zip(r["zip"]), county=norm_county(r["county"]),
                lat=to_float(r["lat"]), lon=to_float(r["lon"]), phone=norm_phone(r["phone"]),
                url="https://www.washingtonconnection.org/home/", hours=clean(r["hours"]),
                modality=["in_person", "phone", "virtual"], cost="free", eligibility_notes=ELIG,
                source_id=SOURCE["id"], source_name=SOURCE["name"], source_publisher=SOURCE["publisher"],
                source_url=PAGE, retrieved_at=clean(r["checked_on"]), license=SOURCE["license"],
            ))
    return out
