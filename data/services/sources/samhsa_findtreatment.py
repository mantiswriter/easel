"""SAMHSA FindTreatment.gov facilities in WA with programs for pregnant/postpartum people."""
from __future__ import annotations

import json

from lib.common import (clean, http_get, norm_phone, norm_url, norm_zip, qs, read_raw,
                        save_raw, stable_id, title_case, to_float)
from lib.schema import make_record

WA_STATE_ID = 15  # FindTreatment's own state ID (not FIPS); found by probing limitType=0.
BASE = "https://findtreatment.gov/locator/exportsAsJson/v2"
SOURCE = {
    "id": "samhsa_findtreatment",
    "name": "FindTreatment.gov locator export (WA, pregnant/postpartum programs)",
    "publisher": "SAMHSA (U.S. Dept. of Health and Human Services)",
    "url": BASE + "?" + qs({"sAddr": '"-122.33,47.61"', "limitType": 0, "limitValue": WA_STATE_ID,
                            "pageSize": 2000, "page": 1}),
    "landing_url": "https://findtreatment.gov/",
    "license": "Public domain (U.S. federal government work)",
    "terms_note": "Public API documented in the FindTreatment Developer Guide "
                  "(https://findtreatment.gov/assets/FindTreatment-Developer-Guide.pdf); no reuse restriction stated.",
    "refresh": "SAMHSA updates facility data continuously.",
    "checked_on": "2026-12-04",
    "check_notes": "631 WA facilities returned; 84 list 'Pregnant/postpartum women' under Special Programs/Groups. "
                   "Only those 84 are kept.",
    "status": "PASS",
}
FILE = "wa_facilities.json"
PW = "Pregnant/postpartum women"
TYPE_TAGS = {"SA": "substance_use_treatment", "MH": "mental_health", "OTP": "opioid_treatment_program"}


def fetch(raw_dir):
    rows, page = [], 1
    while True:
        url = BASE + "?" + qs({"sAddr": '"-122.33,47.61"', "limitType": 0, "limitValue": WA_STATE_ID,
                               "pageSize": 2000, "page": page})
        j = json.loads(http_get(url))
        rows += j.get("rows", [])
        if page >= int(j.get("totalPages") or 1):
            break
        page += 1
    save_raw(SOURCE["id"], FILE, json.dumps({"rows": rows}).encode(), SOURCE["url"])


def _svc(r, code):
    for s in r.get("services") or []:
        if s.get("f2") == code:
            return s.get("f3") or ""
    return ""


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out = []
    for r in json.loads(data)["rows"]:
        if r.get("state") != "WA" or PW not in _svc(r, "SG"):
            continue
        tags = ["pregnant_postpartum_program"]
        t = TYPE_TAGS.get(r.get("typeFacility"))
        if t:
            tags.append(t)
        langs = []
        for x in (_svc(r, "SL") + ";" + _svc(r, "OL")).split(";"):
            x = x.strip()
            if x.lower().startswith("sign language"):
                langs.append("Sign language")
            elif x and not x.lower().startswith("other languages") and "English" not in x:
                langs.append(x)
        name, sub = clean(r.get("name1")), clean(r.get("name2"))
        addr = ", ".join(x for x in (clean(r.get("street1")), clean(r.get("street2"))) if x)
        out.append(make_record(
            # Sites sharing a P.O. box (Triumph's Casita and Riel House) differ only by name2.
            id=stable_id(SOURCE["id"], name, r.get("street1"), r.get("zip"), *([sub] if sub else [])),
            name=title_case(f"{name} ({sub})" if sub else name),
            org=title_case(name),
            service_tags=tags,
            address=title_case(addr),
            city=title_case(r.get("city")),
            zip=norm_zip(r.get("zip")),
            lat=to_float(r.get("latitude")),
            lon=to_float(r.get("longitude")),
            phone=norm_phone(r.get("intake1") or r.get("phone")),
            url=norm_url(r.get("website")),
            languages=sorted(set(langs)),
            attributes={
                "facility_type": r.get("typeFacility"),
                "payment_accepted": _svc(r, "PAY") or None,
                "service_setting": _svc(r, "SET") or None,
                "hotline": norm_phone(r.get("hotline1")),
            },
            source_id=SOURCE["id"],
            source_url=SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            license=SOURCE["license"],
        ))
    return out
