"""CMS Rural Health Clinic Enrollments (federal, public domain): Medicare-enrolled rural health clinics in WA.

Rural health clinics are primary care clinics in rural areas. The CMS file has no county, so each clinic's county
comes from the Census 2020 ZCTA-to-county relationship file: a clinic gets a county only when its ZIP's land area
lies at least 90% in one WA county. Otherwise the county is left blank (never guessed: land area does not say which
county the town is in) and the service area lists each county holding at least 10% of the ZIP's land.
"""
from __future__ import annotations

import csv
import io
import json

from lib.common import http_get, norm_phone, norm_zip, read_raw, save_raw, stable_id, title_case
from lib.schema import make_record

DATASET = "4409ba96-4c24-416d-86ea-7104a5ed121a"  # Rural Health Clinic Enrollments, 2026-10-01 release
API = f"https://data.cms.gov/data-api/v1/dataset/{DATASET}/data?filter[STATE]=WA&size=5000"
ZCTA = "https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt"
SOURCE = {
    "id": "cms_rhc",
    "name": "Rural Health Clinic Enrollments (Medicare)",
    "publisher": "Centers for Medicare & Medicaid Services (CMS)",
    "url": API,
    "landing_url": "https://data.cms.gov/provider-characteristics/hospitals-and-other-facilities/rural-health-clinic-enrollments",
    "license": "Public domain (U.S. federal government work); county from U.S. Census Bureau ZCTA relationship file",
    "terms_note": "Federal open data, no reuse restriction. Read through the documented data.cms.gov data API "
                  "(https://data.cms.gov/api-docs), filtered to WA. Census relationship file filtered to WA.",
    "refresh": "CMS releases the file quarterly (this one 2026-10-01, published 2026-10-19).",
    "checked_on": "2026-12-05",
    "check_notes": "112 WA enrollments. Supports clinic name (doing-business-as), operator, address, phone. No county, "
                   "hours, services or Apple Health acceptance in the file. The Provider of Services QIES file no "
                   "longer carries rural health clinics (WA rows are hospitals only), so the enrollment file is used.",
    "status": "PASS",
}
FILE, ZFILE = "enrollments.json", "zcta_county_wa.csv"
WA_FIPS = "53"


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(API, timeout=120), API)
    txt = http_get(ZCTA, timeout=300).decode("utf-8-sig", errors="replace")
    rows = csv.DictReader(io.StringIO(txt), delimiter="|")
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["zcta", "county", "land_part", "zcta_land"])
    for r in rows:
        geo = r.get("GEOID_COUNTY_20") or ""
        if geo.startswith(WA_FIPS) and r.get("GEOID_ZCTA5_20"):
            w.writerow([r["GEOID_ZCTA5_20"], r["NAMELSAD_COUNTY_20"], r["AREALAND_PART"], r["AREALAND_ZCTA5_20"]])
    save_raw(SOURCE["id"], ZFILE, out.getvalue().encode(), ZCTA)


def _zip_counties(raw_dir) -> dict[str, list[tuple[float, str]]]:
    """ZIP -> [(share of the ZIP's land area, county)], largest share first."""
    data, _ = read_raw(raw_dir, SOURCE["id"], ZFILE)
    out: dict[str, list[tuple[float, str]]] = {}
    for r in csv.DictReader(io.StringIO(data.decode())):
        total = float(r["zcta_land"] or 0)
        share = float(r["land_part"] or 0) / total if total else 0
        out.setdefault(r["zcta"], []).append((share, r["county"].replace(" County", "")))
    return {z: sorted(v, reverse=True) for z, v in out.items()}


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    zc = _zip_counties(raw_dir)
    out, seen = [], set()
    for r in json.loads(data):
        if r.get("STATE") != "WA":
            continue
        org = title_case(r.get("ORGANIZATION NAME"))
        name = title_case(r.get("DOING BUSINESS AS NAME")) or org
        addr = title_case(" ".join(x for x in (r.get("ADDRESS LINE 1"), r.get("ADDRESS LINE 2")) if x))
        key = (name, addr)
        if key in seen:  # same clinic enrolled more than once (e.g. several NPIs)
            continue
        seen.add(key)
        z = norm_zip(r.get("ZIP CODE"))
        parts = zc.get((z or "")[:5], [])
        county = parts[0][1] if parts and parts[0][0] >= 0.9 else None
        area = [county] if county else [c for sh, c in parts if sh >= 0.1]
        out.append(make_record(
            id=stable_id(SOURCE["id"], r.get("ENROLLMENT ID")),
            name=name, org=org,
            service_tags=["primary_care"],
            address=addr, city=title_case(r.get("CITY")), zip=z,
            county=county, service_area=area,
            phone=norm_phone(r.get("TELEPHONE NUMBER")),
            eligibility_notes="Medicare-certified rural health clinic (primary care in a rural area). Call to ask "
                              "about pediatric care, new patients and which insurance it takes.",
            attributes={"ccn": r.get("CCN"), "npi": r.get("NPI"), "rhc_enrollment_id": r.get("ENROLLMENT ID"),
                        "county_basis": ("Census 2020 ZCTA-county relationship: >=90% of the ZIP's land area" if county
                                         else "ZIP spans several counties (Census 2020 ZCTA-county relationship, "
                                              ">=10% of land area each); clinic county not stated in the CMS file")},
            source_id=SOURCE["id"], source_url=SOURCE["landing_url"],
            retrieved_at=meta.get("retrieved_at"), license=SOURCE["license"],
        ))
    return out
