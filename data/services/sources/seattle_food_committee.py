"""Seattle Food Committee member food banks (WordPress REST API on seattlefoodcommittee.org).

The Seattle Food Committee is a coalition of Seattle food banks hosted by Solid Ground (a nonprofit).
Each food bank post has a short "Website: ... Phone: ... Address: ..." block; we keep those facts.
"""
from __future__ import annotations

import html as htmllib
import json
import re

from lib.common import clean, http_get, norm_phone, norm_url, norm_zip, read_raw, save_raw, stable_id
from lib.schema import make_record

API = "https://www.seattlefoodcommittee.org/wp-json/wp/v2/food_bank"
SOURCE = {
    "id": "seattle_food_committee",
    "name": "Seattle Food Committee food bank list",
    "publisher": "Seattle Food Committee (hosted by Solid Ground)",
    "url": API + "?per_page=100",
    "landing_url": "https://www.seattlefoodcommittee.org/",
    "license": "Facts from seattlefoodcommittee.org; no reuse restriction found ('All Rights Reserved' footer)",
    "terms_note": "No terms of use or scraping restriction on the site. We copy only facts (name, address, "
                  "phone, website) and link each row to its Seattle Food Committee page.",
    "refresh": "Monthly. Each post carries a 'modified' date, kept as source_updated_at.",
    "checked_on": "2026-12-04",
    "check_notes": "32 food bank posts via the public WP REST API. Posts marked 'more information coming soon' "
                   "with no address or phone are skipped.",
    "status": "PASS (caveat)",
    "sector": "nonprofit",
}
FILE = "food_banks.json"
_TAG = re.compile(r"<[^>]+>")
_FIELD = re.compile(r"(Website|Phone|Address)\s*:\s*(.*?)(?=(?:Website|Phone|Address|Hours|Email)\s*:|$)", re.S | re.I)
_ADDR = re.compile(r"^(?P<street>.+?),\s*(?P<city>[A-Za-z .'-]+),\s*WA\.?\s*(?P<zip>\d{5})?", re.I)


def fetch(raw_dir):
    items, page = [], 1
    while True:
        batch = json.loads(http_get(f"{API}?per_page=100&page={page}"))
        items += batch
        if len(batch) < 100:
            break
        page += 1
    save_raw(SOURCE["id"], FILE, json.dumps(items).encode(), SOURCE["url"])


def parse_content(content_html: str) -> dict:
    text = clean(htmllib.unescape(_TAG.sub(" ", content_html or ""))) or ""
    found = {}
    for k, v in _FIELD.findall(text):
        found.setdefault(k.lower(), clean(v))
    addr = found.get("address") or ""
    m = _ADDR.match(addr)
    if m:
        found["street"], found["city"], found["zip"] = clean(m["street"]), clean(m["city"]), m["zip"]
    return found


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out = []
    for it in json.loads(data):
        name = clean(htmllib.unescape(it.get("title", {}).get("rendered", "")))
        f = parse_content(it.get("content", {}).get("rendered", ""))
        phone = norm_phone(f.get("phone"))
        street = f.get("street") or (f.get("address") if f.get("address") and any(ch.isdigit() for ch in f["address"]) else None)
        if not name or not (phone or street):
            continue  # "more information coming soon"
        out.append(make_record(
            id=stable_id(SOURCE["id"], it.get("id")),
            name=name,
            org=None,
            sector="nonprofit",
            service_tags=["food_bank"],
            address=street, city=f.get("city") or "Seattle", zip=norm_zip(f.get("zip")),
            service_area=["King"],
            phone=phone,
            url=norm_url(f.get("website")) or it.get("link"),
            source_id=SOURCE["id"],
            source_record_id=str(it.get("id")),
            source_url=it.get("link") or SOURCE["url"],
            retrieved_at=meta.get("retrieved_at"),
            source_updated_at=clean(it.get("modified"))[:10] if it.get("modified") else None,
            license=SOURCE["license"],
        ))
    return out
