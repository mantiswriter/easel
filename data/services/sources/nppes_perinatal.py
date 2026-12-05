"""CMS NPPES NPI Registry: WA birth centers and perinatal provider ORGANIZATIONS.

Individual providers (NPI-1: solo doulas, midwives) are excluded by default because their
'practice location' is often a home address. Set NPPES_INCLUDE_INDIVIDUALS=1 to include them
locally; do not commit that output without a team decision.
"""
from __future__ import annotations

import json
import os

from lib.common import (clean, http_get, norm_phone, norm_zip, qs, read_raw, save_raw,
                        title_case)
from lib.schema import make_record

API = "https://npiregistry.cms.hhs.gov/api/"
SOURCE = {
    "id": "nppes_perinatal",
    "name": "NPPES NPI Registry API (WA birth centers, midwife/doula/lactation organizations)",
    "publisher": "CMS (U.S. Dept. of Health and Human Services)",
    "url": API + "?" + qs({"version": "2.1", "state": "WA", "taxonomy_description": "Birthing", "limit": 200}),
    "landing_url": "https://npiregistry.cms.hhs.gov/api-page",
    "license": "Public domain (U.S. federal government work; NPPES data is public under FOIA)",
    "terms_note": "Public API, 200 results per call, skip up to 1000. Organizations only by default (privacy).",
    "refresh": "NPPES is updated weekly by providers themselves; listings are self-reported.",
    "checked_on": "2026-12-04",
    "check_notes": "WA search hits: 71 'Birthing' (68 primary Clinic/Center, Birthing), 498 'Midwife', 1,200+ 'Doula', "
                   "299 'Lactation' (mostly individuals). Taxonomy code is matched exactly after the fuzzy search.",
    "status": "PASS (caveat)",
}
FILE = "results.json"
# taxonomy code -> (search text, tag)
TAXONOMIES = {
    "261QB0400X": ("Birthing", "birth_center"),
    "176B00000X": ("Midwife", "midwife"),
    "367A00000X": ("Advanced Practice Midwife", "midwife"),
    "374J00000X": ("Doula", "doula"),
    "174N00000X": ("Lactation", "lactation"),
    "163WL0100X": ("Lactation", "lactation"),
}


def _types():
    return ["NPI-2", "NPI-1"] if os.environ.get("NPPES_INCLUDE_INDIVIDUALS") == "1" else ["NPI-2"]


def fetch(raw_dir):
    seen, results = set(), []
    for desc in sorted({v[0] for v in TAXONOMIES.values()}):
        for etype in _types():
            for skip in range(0, 1001, 200):
                url = API + "?" + qs({"version": "2.1", "state": "WA", "taxonomy_description": desc,
                                      "enumeration_type": etype, "limit": 200, "skip": skip})
                res = json.loads(http_get(url)).get("results") or []
                for r in res:
                    if r["number"] not in seen:
                        seen.add(r["number"])
                        results.append(r)
                if len(res) < 200:
                    break
    save_raw(SOURCE["id"], FILE, json.dumps(results).encode(), SOURCE["url"])


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    allow = set(_types())
    out, by_key = [], {}
    for r in json.loads(data):
        if r.get("enumeration_type") not in allow:
            continue
        b = r.get("basic") or {}
        if b.get("status", "A") != "A":
            continue
        tags = sorted({TAXONOMIES[t["code"]][1] for t in r.get("taxonomies", []) if t.get("code") in TAXONOMIES})
        if not tags:
            continue
        loc = next((a for a in r.get("addresses", []) if a.get("address_purpose") == "LOCATION"), None)
        if not loc or loc.get("state") != "WA":
            continue
        if "birth_center" in tags or "midwife" in tags:
            tags.append("prenatal_care")
        name = b.get("organization_name") or " ".join(x for x in (b.get("first_name"), b.get("last_name")) if x)
        addr = ", ".join(x for x in (clean(loc.get("address_1")), clean(loc.get("address_2"))) if x)
        key = (title_case(name), title_case(addr))
        if key in by_key:  # one organization with two NPIs at one address (birth center + midwifery): one row
            prev = by_key[key]
            prev["service_tags"] = sorted(set(prev["service_tags"]) | set(tags))
            prev["phone"] = prev["phone"] or norm_phone(loc.get("telephone_number"))
            prev["attributes"]["other_npis"] = prev["attributes"].get("other_npis", []) + [r["number"]]
            prev["attributes"]["taxonomies"] += [t.get("desc") for t in r.get("taxonomies", [])]
            continue
        out.append(make_record(
            id=f"{SOURCE['id']}:{r['number']}",
            name=title_case(name),
            service_tags=sorted(set(tags)),
            address=title_case(addr),
            city=title_case(loc.get("city")),
            zip=norm_zip(loc.get("postal_code")),
            phone=norm_phone(loc.get("telephone_number")),
            attributes={"npi": r["number"], "enumeration_type": r.get("enumeration_type"),
                        "taxonomies": [t.get("desc") for t in r.get("taxonomies", [])]},
            source_id=SOURCE["id"],
            source_record_id=str(r["number"]),
            source_url=f"https://npiregistry.cms.hhs.gov/provider-view/{r['number']}",
            retrieved_at=meta.get("retrieved_at"),
            source_updated_at=clean(b.get("last_updated")),
            license=SOURCE["license"],
        ))
        by_key[key] = out[-1]
    return out
