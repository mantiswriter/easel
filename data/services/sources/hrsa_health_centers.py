"""HRSA Health Center Service Delivery and Look-Alike Sites (federal, public domain)."""
from __future__ import annotations

import csv
import re
import io

from lib.common import (clean, norm_county, norm_phone, norm_url, norm_zip, read_raw,
                        save_raw, http_get, to_float, title_case)
from lib.schema import make_record, prog

SOURCE = {
    "id": "hrsa_health_centers",
    "name": "Health Center Service Delivery and Look-Alike Sites",
    "publisher": "HRSA (U.S. Dept. of Health and Human Services)",
    "url": "https://data.hrsa.gov/DataDownload/DD_Files/Health_Center_Service_Delivery_and_LookAlike_Sites.csv",
    "landing_url": "https://data.hrsa.gov/data/download",
    "license": "Public domain (U.S. federal government work)",
    "terms_note": "Federal data; no reuse restriction. National file, filtered to WA at build time; raw file not committed.",
    "refresh": "HRSA rebuilds the file daily.",
    "checked_on": "2026-12-04",
    "check_notes": "Official HRSA download. File Last-Modified 2026-12-04; 443 active WA service sites. "
                   "Supports: site name, address, phone, URL, hours/week, county, lat/lon, operator.",
    "status": "PASS",
}
FILE = "sites.csv"


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(SOURCE["url"], timeout=300), SOURCE["url"])


_ONLY = re.compile(r"\b(dental|wic|behavioral)\b", re.I)
_MED = re.compile(r"medical|primary|family medicine|pediatric|women", re.I)


def site_tags(name):
    """HRSA lists service sites, not services. Every site is a health center; primary care is assumed only when the
    site's own name does not say it is a dental, WIC or behavioral health site (round 24 audit: e.g. 'Mobile Dental
    Unit' had been tagged primary_care)."""
    n = name or ""
    if not _ONLY.search(n) or _MED.search(n):
        return ["health_center", "primary_care"]
    tags = ["health_center"]
    if re.search(r"\bdental\b", n, re.I):
        tags.append("dental_care")
    if re.search(r"\bbehavioral\b", n, re.I):
        tags.append("mental_health")
    return tags


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig", errors="replace")))
    out = []
    for r in rows:
        if r.get("Site State Abbreviation") != "WA":
            continue
        if (r.get("Site Status Description") or "").strip() != "Active":
            continue
        if "Service" not in (r.get("Health Center Type Description") or ""):
            continue  # administrative-only sites
        hours = clean(r.get("Operating Hours per Week"))
        hc_type = clean(r.get("Health Center Type"))
        out.append(make_record(
            id=f"{SOURCE['id']}:{clean(r.get('BPHC Assigned Number'))}",
            name=title_case(r.get("Site Name")),
            org=title_case(r.get("Health Center Name")),
            service_tags=site_tags(r.get("Site Name")),
            programs=[prog("apple_health_pregnancy", "enrollment_help"),
                      prog("apple_health_kids", "enrollment_help")],
            address=title_case(r.get("Site Address")),
            city=title_case(r.get("Site City")),
            zip=norm_zip(r.get("Site Postal Code")),
            county=norm_county(r.get("Complete County Name") or r.get("County Equivalent Name")),
            lat=to_float(r.get("Geocoding Artifact Address Primary Y Coordinate")),
            lon=to_float(r.get("Geocoding Artifact Address Primary X Coordinate")),
            phone=norm_phone(r.get("Site Telephone Number")),
            url=norm_url(r.get("Site Web Address")),
            hours=f"{float(hours):g} hours/week" if to_float(hours) else None,
            eligibility_notes="Serves everyone regardless of ability to pay; sliding fee scale.",
            attributes={
                "health_center_type": hc_type,
                "location_setting": clean(r.get("Health Center Service Delivery Site Location Setting Description")),
                "operating_calendar": clean(r.get("Health Center Operating Calendar")),
                "site_npi": clean(r.get("FQHC Site NPI Number")),
            },
            source_id=SOURCE["id"],
            source_record_id=clean(r.get("BPHC Assigned Number")),
            source_url=SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            source_updated_at=_mdY(r.get("Data Warehouse Record Create Date")),
            license=SOURCE["license"],
        ))
    return out


def _mdY(s):
    s = clean(s)
    if s and len(s) == 10 and s[2] == "/":
        return f"{s[6:]}-{s[:2]}-{s[3:5]}"
    return None
