"""Head Start / Early Head Start centers in WA from the HeadStart.gov Center Locator."""
from __future__ import annotations

import json

from lib.common import (clean, http_get, norm_county, norm_phone, norm_zip, read_raw,
                        save_raw, title_case, to_float)
from lib.schema import make_record, prog

SOURCE = {
    "id": "headstart_locator",
    "name": "Head Start Center Locator (WA)",
    "publisher": "Office of Head Start, ACF (U.S. Dept. of Health and Human Services)",
    "url": "https://headstart.gov/eclkc-apis/locator/center?state=WA",
    "landing_url": "https://headstart.gov/center-locator",
    "license": "Public domain (U.S. federal government work). 'Head Start' word marks are HHS trademarks; used only to name the program.",
    "terms_note": "JSON endpoint the public locator page calls. HHS site content is public domain.",
    "refresh": "Locator page says 'Last Updated: December 3, 2026'.",
    "checked_on": "2026-12-04",
    "check_notes": "360 WA centers (type 1 HS 179, 2 EHS 105, 3/4 Migrant & Seasonal 40, 5/6 AIAN 36); "
                   "6 marked Closed are dropped. Type labels taken from the locator's own JavaScript. "
                   "A center listed once per program type (e.g. HS + EHS at one address) becomes one record "
                   "with both tags and summed slots.",
    "status": "PASS",
}
FILE = "wa_centers.json"
# Locator type codes -> tags. Only type 2 is labelled Early Head Start by the locator.
TYPE_TAGS = {1: ["head_start"], 2: ["early_head_start"], 3: ["migrant_seasonal_head_start"],
             4: ["migrant_seasonal_head_start"], 5: ["aian_head_start"], 6: ["aian_head_start"]}


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(SOURCE["url"]), SOURCE["url"])


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out = []
    by_place = {}  # the locator lists one center once per program type (e.g. HS + EHS); merge them
    for d in json.loads(data).get("documents", []):
        if d.get("state") != "WA" or d.get("status") == "Closed":
            continue
        t = int(d.get("type") or 0)
        tags = TYPE_TAGS.get(t, ["head_start"])
        p = d.get("program") or {}
        addr = ", ".join(x for x in (clean(d.get("addressLineOne")), clean(d.get("addressLineTwo"))) if x)
        key = ((clean(d.get("name")) or "").lower(), (addr or "").lower(), norm_zip(d.get("zipFive")))
        if key in by_place:
            r = by_place[key]
            r["service_tags"] += [x for x in tags if x not in r["service_tags"]]
            if t == 2 and not r["programs"]:
                r["programs"] = [prog("early_head_start", "delivers")]
            a = r["attributes"]
            a["slots"] = (a.get("slots") or 0) + (d.get("slots") or 0)
            a["locator_types"] = sorted(set(a["locator_types"] + [t]))
            a["merged_cids"] = a.get("merged_cids", []) + [str(d.get("cid"))]
            continue
        by_place[key] = make_record(
            id=f"{SOURCE['id']}:{d.get('cid')}",
            name=clean(d.get("name")),
            org=clean(p.get("name")),
            service_tags=list(tags),
            programs=[prog("early_head_start", "delivers")] if t == 2 else [],
            address=title_case(addr),
            city=title_case(d.get("city")),
            zip=norm_zip(d.get("zipFive")),
            county=norm_county(d.get("county")),
            lat=to_float(d.get("latitude")),
            lon=to_float(d.get("longitude")),
            phone=norm_phone(p.get("registrationPhone") or d.get("phone")),
            attributes={"slots": d.get("slots"), "grant_number": d.get("grantNumber"),
                        "locator_types": [t], "status": d.get("status"),
                        "center_phone": norm_phone(d.get("phone"))},
            source_id=SOURCE["id"],
            source_record_id=str(d.get("cid")),
            source_url=SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            license="Public domain (U.S. federal government work)",
        )
        out.append(by_place[key])
    return out
