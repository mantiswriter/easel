"""Planned Parenthood health centers in Washington (each center's own page on plannedparenthood.org).

fetch(): collect in-person center links from the three affiliate location pages that cover WA,
then download each center page. normalize(): read the MedicalClinic JSON-LD block on each page.
Only facts are kept (name, address, phone, coordinates, page URL); each row links to its page.
"""
from __future__ import annotations

import json
import re
import time

from lib.common import (clean, http_get, norm_phone, norm_zip, read_raw, save_raw, stable_id,
                        to_float)
from lib.schema import make_record

BASE = "https://www.plannedparenthood.org"
AFFILIATE_PAGES = [
    BASE + "/planned-parenthood-great-northwest-hawaii-alaska-indiana-kentuck/patients/health-center-locations",
    BASE + "/planned-parenthood-greater-washington-north-idaho",
    BASE + "/planned-parenthood-columbia-willamette",
]
SOURCE = {
    "id": "planned_parenthood_wa",
    "name": "Planned Parenthood health center pages (Washington)",
    "publisher": "Planned Parenthood Federation of America and its WA affiliates",
    "url": BASE + "/health-center/washington",
    "landing_url": BASE + "/health-center",
    "license": "Facts only from plannedparenthood.org; non-commercial; each row links to its center page",
    "terms_note": "PPFA terms bar reprinting text or documents for bulk or commercial use. We copy only "
                  "facts (name, address, phone, coordinates) and link each row to its page. No text is reproduced.",
    "refresh": "Monthly. Pages are live; centers open, close and move.",
    "checked_on": "2026-12-04",
    "check_notes": "Official affiliate pages. Three affiliates cover WA: Great Northwest/Hawaii/Alaska/Indiana/Kentucky "
                   "(western WA), Greater Washington and North Idaho (eastern WA, Skagit, San Juans), Columbia "
                   "Willamette (Vancouver). Center pages carry schema.org MedicalClinic JSON-LD. Virtual/telehealth "
                   "entries are skipped. 2026-12-04: plannedparenthood.org answered the builder's "
                   "self-identified client with HTTP 403 (bot protection) on the state and center pages, so no rows "
                   "are in the build. We do not disguise the client to get past it; link out to "
                   "plannedparenthood.org/health-center until PPFA gives a feed or a person checks each page.",
    "status": "PENDING (blocked)",
    "sector": "nonprofit",
}
INDEX = "centers.json"
_LINK = re.compile(r'href="((?:https://www\.plannedparenthood\.org)?/health-center/washington/[^"#?]+)"')
_LDJSON = re.compile(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', re.S | re.I)
_SKIP = re.compile(r"virtual|telehealth|-vc-|online", re.I)


def center_links(html: str) -> list[str]:
    out = []
    for href in _LINK.findall(html):
        url = href if href.startswith("http") else BASE + href
        url = url.rstrip("/")
        # center pages are /health-center/washington/<city>/<zip>/<slug>
        if url.count("/") < 7 or _SKIP.search(url) or url in out:
            continue
        out.append(url)
    return out


def _file_for(url: str) -> str:
    return "center_" + re.sub(r"[^a-z0-9]+", "_", url.rsplit("/", 1)[-1].lower())[:80] + ".html"


def fetch(raw_dir):
    urls = []
    for page in AFFILIATE_PAGES + [SOURCE["url"]]:
        try:
            html = http_get(page).decode("utf-8", "replace")
        except Exception as e:  # one affiliate page failing should not stop the rest
            print(f"  warn: {page}: {e}")
            continue
        urls += [u for u in center_links(html) if u not in urls]
    if not urls:
        raise RuntimeError("no Washington center links found on the affiliate pages")
    index = []
    for u in urls:
        time.sleep(1)  # be polite
        fn = _file_for(u)
        save_raw(SOURCE["id"], fn, http_get(u), u)
        index.append({"url": u, "file": fn})
    save_raw(SOURCE["id"], INDEX, json.dumps(index, indent=1).encode(), SOURCE["url"])


def _clinic(blocks):
    """Find the first JSON-LD object that looks like a clinic with a postal address."""
    stack = list(blocks)
    while stack:
        o = stack.pop(0)
        if isinstance(o, list):
            stack += o
        elif isinstance(o, dict):
            if isinstance(o.get("address"), dict) and o.get("name"):
                return o
            stack += [v for k, v in o.items() if k == "@graph" or isinstance(v, (dict, list))]
    return None


def parse_center(html: str):
    blocks = []
    for raw in _LDJSON.findall(html):
        try:
            blocks.append(json.loads(raw.strip()))
        except ValueError:
            continue
    return _clinic(blocks)


def normalize(raw_dir):
    data, _ = read_raw(raw_dir, SOURCE["id"], INDEX)
    out = []
    for item in json.loads(data):
        html, meta = read_raw(raw_dir, SOURCE["id"], item["file"])
        c = parse_center(html.decode("utf-8", "replace"))
        if not c:
            continue
        a = c["address"]
        if (clean(a.get("addressRegion")) or "WA").upper() not in ("WA", "WASHINGTON"):
            continue
        geo = c.get("geo") or {}
        street = clean(a.get("streetAddress"))
        city = clean(a.get("addressLocality"))
        if not street or _SKIP.search(clean(c.get("name")) or ""):
            continue  # telehealth-only entries have no street address
        desc = (c.get("description") or "").lower()
        tags = ["family_planning"] + (["pregnancy_testing"] if "pregnancy test" in desc else [])
        out.append(make_record(
            id=stable_id(SOURCE["id"], item["url"]),
            name=clean(c.get("name")),
            org=clean((c.get("parentOrganization") or {}).get("name")) if isinstance(c.get("parentOrganization"), dict)
            else "Planned Parenthood",
            sector="nonprofit",
            service_tags=tags,
            address=street, city=city, zip=norm_zip(a.get("postalCode")),
            lat=to_float(geo.get("latitude")), lon=to_float(geo.get("longitude")),
            phone=norm_phone(c.get("telephone")),
            url=item["url"],
            attributes={"affiliate_phone_note": "Calls may go to the affiliate's central line."},
            source_id=SOURCE["id"],
            source_record_id=item["url"].rsplit("/", 1)[-1],
            source_url=item["url"],
            retrieved_at=meta.get("retrieved_at"),
            license=SOURCE["license"],
        ))
    return out
