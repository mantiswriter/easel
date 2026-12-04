"""WA DOH WIC clinic locations (ArcGIS feature service published by WA DOH)."""
from __future__ import annotations

import json

from lib.common import (clean, epoch_ms_to_date, http_get, norm_county, norm_phone, norm_zip,
                        qs, read_raw, save_raw, title_case, to_float)
from lib.schema import make_record, prog

LAYER = "https://services8.arcgis.com/rGGrs6HCnw87OFOT/arcgis/rest/services/Clinics/FeatureServer/0"
SOURCE = {
    "id": "doh_wic_clinics",
    "name": "WIC Clinics (WA DOH GIS)",
    "publisher": "Washington State Department of Health",
    "url": LAYER + "/query?" + qs({"where": "1=1", "outFields": "*", "outSR": 4326, "f": "json"}),
    "landing_url": "https://geo.wa.gov/ (item 388ecb3cd6af4829bad72dd8c795ba98); also https://doh.wa.gov/data-and-statistical-reports/data-systems/geographic-information-system/downloadable-data-sets",
    "license": "WA DOH public GIS data; no-warranty disclaimer, no reuse restriction",
    "terms_note": "Public ArcGIS item owned by WADOHAdmin. License field is a no-warranty disclaimer only.",
    "refresh": "Rows last edited 2024-09-04 (clinic 'Updated' dates July 2024). STALE: confirm against the DOH WIC clinic locator before relying on a site.",
    "checked_on": "2026-12-04",
    "check_notes": "207 clinics with agency, address, phone, county, coordinates. Data is ~2 years old, so the "
                   "validator raises a stale warning on every row.",
    "status": "PASS (caveat)",
}
FILE = "clinics.json"


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(SOURCE["url"]), SOURCE["url"])


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out = []
    for f in json.loads(data).get("features", []):
        a = f.get("attributes", {})
        g = f.get("geometry") or {}
        addr = ", ".join(x for x in (clean(a.get("Address1")), clean(a.get("Address2"))) if x)
        lat = to_float(a.get("Y_coord")) or to_float(g.get("y"))
        lon = to_float(a.get("X_coord")) or to_float(g.get("x"))
        out.append(make_record(
            id=f"{SOURCE['id']}:{a.get('ClinicID')}",
            name=clean(a.get("ClinicName")),
            org=clean(a.get("AgencyName")),
            service_tags=["wic_clinic"],
            programs=[prog("wic", "delivers")],
            address=title_case(addr),
            city=title_case(a.get("City")),
            zip=norm_zip(a.get("Zip")),
            county=norm_county(a.get("County")),
            lat=lat, lon=lon,
            phone=norm_phone(a.get("PhoneNumber")),
            url="https://doh.wa.gov/you-and-your-family/wic",
            attributes={"alternate_id": a.get("AlternateID"), "location_note": clean(a.get("Additional_Info"))},
            source_id=SOURCE["id"],
            source_record_id=str(a.get("ClinicID")),
            source_url=SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            source_updated_at=epoch_ms_to_date(a.get("Updated")),
            license=SOURCE["license"],
        ))
    return out
