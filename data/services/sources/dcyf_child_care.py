"""DCYF licensed child care centers (data.wa.gov was8-3ni8). School-age-only programs dropped."""
from __future__ import annotations

import json
import re

from lib.common import (WA_BBOX, clean, http_get, norm_county, norm_zip, qs, read_raw, save_raw,
                        title_case, to_float)
from lib.schema import make_record, prog

DATASET = "was8-3ni8"
SOURCE = {
    "id": "dcyf_child_care",
    "name": "DCYF Licensed Childcare Center and School Age Program Providers",
    "publisher": "WA Department of Children, Youth, and Families (via data.wa.gov)",
    "url": f"https://data.wa.gov/resource/{DATASET}.json?" + qs({"$limit": 50000}),
    "landing_url": f"https://data.wa.gov/d/{DATASET}",
    "license": "data.wa.gov open data (free to use for most any purpose)",
    "terms_note": "data.wa.gov About page: content 'may be used for free by anyone for most any purpose'; "
                  "no extra restriction on this dataset. Personal contact names/emails in the source are NOT kept.",
    "refresh": "Rows updated 2026-11-06 (point-in-time extract of active licenses).",
    "checked_on": "2026-12-04",
    "check_notes": "2,543 active licenses incl. school-age programs. We keep centers that are not school-age only, "
                   "tag infant care from the starting age, and link Working Connections as 'ask about subsidy' "
                   "(WCCC is used at licensed providers; the dataset does not say who has open subsidy slots). "
                   "Lat/lon 0.0000/0.0000 (about 700 rows) means not geocoded and is kept as no coordinates.",
    "status": "PASS",
}
FILE = "providers.json"
DROP = {"primarycontactpersonname", "primarycontactemail", "primarylicensor"}


def fetch(raw_dir):
    rows = json.loads(http_get(SOURCE["url"], timeout=180))
    rows = [{k: v for k, v in r.items() if k not in DROP} for r in rows]  # never cache personal fields
    save_raw(SOURCE["id"], FILE, json.dumps(rows).encode(), SOURCE["url"])


def _months(s):
    """'birth' -> 0, '1 month' -> 1, '2 years 6 months' -> 30."""
    s = (s or "").lower().strip()
    if s.startswith("birth"):
        return 0
    y = re.search(r"(\d+)\s*years?", s)
    m = re.search(r"(\d+)\s*months?", s)
    if not (y or m):
        return None
    return (int(y.group(1)) * 12 if y else 0) + (int(m.group(1)) if m else 0)


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out, seen = [], set()
    for r in json.loads(data):
        ftype = (r.get("facilitytypegeneric") or "").upper()
        if "SCHOOL-AGE" in ftype or "SCHOOL AGE" in ftype:
            continue
        if (r.get("latestoperatingstatus") or "Active") != "Active" or r.get("physicalstate", "WA") != "WA":
            continue
        start = _months(r.get("startingage"))
        tags = ["child_care_center"] + (["infant_care"] if start is not None and start < 12 else [])
        ssps = clean(r.get("sspsprovidernumber"))
        rid = clean(r.get("famlinkid")) or clean(r.get("wacompassid"))
        lat, lon = to_float(r.get("physciallatitude")), to_float(r.get("physicallongitude"))
        if not lat and not lon:  # source uses 0.0000/0.0000 for "not geocoded"
            lat = lon = None
        bad_geo = lat is not None and not (WA_BBOX["lat_min"] <= lat <= WA_BBOX["lat_max"]
                                           and WA_BBOX["lon_min"] <= (lon or 0) <= WA_BBOX["lon_max"])
        if bad_geo:  # WA address geocoded to another state (6 rows in the 2026-12 file): keep the address, drop the point
            lat = lon = None
        if rid in seen:  # the file lists a few providers twice with identical fields
            continue
        seen.add(rid)
        out.append(make_record(
            id=f"{SOURCE['id']}:{rid}",
            name=title_case(r.get("doingbusinessas") or r.get("providername")),
            org=title_case(r.get("providername")),
            service_tags=tags,
            programs=[prog("working_connections_child_care", "ask_about_subsidy")],
            address=title_case(r.get("physicalstreetaddress")),
            city=title_case(r.get("physicalcity")),
            zip=norm_zip(r.get("physicalzip")),
            county=norm_county(r.get("physicalcounty")),
            lat=lat,
            lon=lon,
            url="https://www.findchildcarewa.org/",
            attributes={
                "facility_type": clean(r.get("facilitytypegeneric")),
                "capacity": r.get("licensecapacity"),
                "ages": f"{clean(r.get('startingage'))} to {clean(r.get('endingage'))}",
                "early_achievers": clean(r.get("eaparticipation")),
                "has_ssps_provider_number": bool(ssps),
                "dcyf_region": clean(r.get("region")),
                **({"geocode_dropped": "source coordinates fall outside WA"} if bad_geo else {}),
            },
            source_id=SOURCE["id"],
            source_record_id=rid,
            source_url=SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            license=SOURCE["license"],
        ))
    return out
