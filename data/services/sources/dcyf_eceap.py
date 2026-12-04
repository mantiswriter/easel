"""DCYF ECEAP sites (data.wa.gov f8ky-qzze). State preschool for 3-4 year olds (older siblings)."""
from __future__ import annotations

import json
import re

from lib.common import (clean, http_get, norm_county, norm_phone, norm_zip, qs, read_raw,
                        save_raw, stable_id, title_case, to_float)
from lib.schema import make_record

DATASET = "f8ky-qzze"
SOURCE = {
    "id": "dcyf_eceap",
    "name": "DCYF ECEAP Sites",
    "publisher": "WA Department of Children, Youth, and Families (via data.wa.gov)",
    "url": f"https://data.wa.gov/resource/{DATASET}.json?" + qs({"$limit": 50000}),
    "landing_url": f"https://data.wa.gov/d/{DATASET}",
    "license": "data.wa.gov open data (free to use for most any purpose)",
    "terms_note": "Same data.wa.gov terms as dcyf_child_care. Contact names and emails are NOT kept.",
    "refresh": "Rows updated 2026-11-06; school year 2026-2027.",
    "checked_on": "2026-12-04",
    "check_notes": "469 active ECEAP sites. ECEAP is ages 3-5, outside pregnancy/postnatal scope, "
                   "so it has no program link; kept for families with older children.",
    "status": "PASS (caveat)",
}
FILE = "sites.json"
DROP = {"enrollmentemail", "primary_contact_work_email", "siteprimarycontactname"}


def fetch(raw_dir):
    rows = json.loads(http_get(SOURCE["url"], timeout=180))
    rows = [{k: v for k, v in r.items() if k not in DROP} for r in rows]
    save_raw(SOURCE["id"], FILE, json.dumps(rows).encode(), SOURCE["url"])


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out = []
    for r in json.loads(data):
        if r.get("physicalstate", "WA") != "WA":
            continue
        rid = clean(r.get("organizationrelationshipid")) or clean(r.get("organizationid"))
        lat, lon = to_float(r.get("latitude")), to_float(r.get("longitude"))
        if not lat and not lon:  # source uses 0.0000/0.0000 for "not geocoded"
            lat = lon = None
        alt = clean(r.get("alternatesitename"))
        if alt and re.search(r"\S+@\S+\.\w+", alt):  # some rows hold a staff email here; never output it
            alt = None
        out.append(make_record(
            id=f"{SOURCE['id']}:{rid}" if rid else stable_id(SOURCE["id"], r.get("sitename"), r.get("physicalstreetaddress1")),
            name=alt or clean(r.get("sitename")),
            org=clean(r.get("subcontractorname")) or clean(r.get("contractorname")),
            service_tags=["eceap"],
            address=title_case(r.get("physicalstreetaddress1")),
            city=title_case(r.get("physicalcity")),
            zip=norm_zip(r.get("physicalzipcode")),
            county=norm_county(r.get("physicalcounty")),
            lat=lat,
            lon=lon,
            phone=norm_phone(r.get("siteenrollmentphonenumber") or r.get("primarycontactphonenumber")),
            url="https://www.dcyf.wa.gov/services/early-learning-providers/eceap",
            attributes={"slots": r.get("totaleceapslots"), "school_year": r.get("schoolyear"),
                        "facility_type": clean(r.get("facilitytype")),
                        "contractor": clean(r.get("contractorname"))},
            source_id=SOURCE["id"],
            source_record_id=rid,
            source_url=SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            license=SOURCE["license"],
        ))
    return out
