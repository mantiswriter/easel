"""Washington State Community Action Partnership (WSCAP) agency list: the community action agencies that serve
each county (energy, housing, food and other help for low-income households). One record per agency."""
from __future__ import annotations

import json

from lib.common import clean, http_get, norm_county, norm_phone, read_raw, save_raw, stable_id
from lib.schema import make_record

PAGE = "https://www.wapartnership.org/agencies"
SOURCE = {
    "id": "wscap_caa",
    "name": "Find Your Community Action Agency (WA community action agencies by county)",
    "publisher": "Washington State Community Action Partnership (WSCAP), the state association of community action agencies",
    "url": PAGE,
    "landing_url": PAGE,
    "license": "Public web page (facts: agency names, phones, counties served). Attribute WSCAP.",
    "terms_note": "Public page; we copy agency name, main phone and counties (no email addresses). The list is in the "
                  "page's own embedded data; no API is called.",
    "refresh": "Page last changed 2026-06-03 (page data); read 2026-12-05. Re-read quarterly.",
    "checked_on": "2026-12-05",
    "check_notes": "30 agencies listed, covering all 39 counties. Seattle Conservation Corps is left out (a job-training "
                   "program, not a place to ask for help). The Asotin County agency is based in Lewiston, Idaho.",
    "status": "PASS",
}
FILE = "page.html"
SKIP = {"Seattle Conservation Corps (City of Seattle)"}


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(PAGE), PAGE)


def _items(html: str) -> list[dict]:
    i = html.index("window.pageData=") + len("window.pageData=")
    data = json.JSONDecoder().raw_decode(html[i:])[0]
    lists = data["result"]["serverData"]["lists"]
    return [it for lst in lists.values() for it in lst.get("items", []) if it.get("type") == "node--agency"]


def _counties(vals) -> list[str]:
    out = []
    for v in vals or []:
        c = norm_county(v.split("-")[0])
        if c and c not in out:
            out.append(c)
    return out


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    out = []
    for it in _items(data.decode("utf-8", errors="replace")):
        name = clean(it.get("title"))
        if not name or name in SKIP:
            continue
        phone = norm_phone(it.get("field_phone"))
        counties = _counties(it.get("field_counties"))
        in_state = not (phone or "").startswith("(208)")
        area = ", ".join(clean(c) for c in it.get("field_counties") or [])
        out.append(make_record(
            id=stable_id(SOURCE["id"], name),
            name=name, org=name,
            service_tags=["resource_navigation"],
            county=counties[0] if len(counties) == 1 and in_state else None,
            service_area=counties, phone=phone, url=PAGE,
            eligibility_notes=(f"Community action agency for {area}. Community action agencies help low-income "
                               "households with energy bills, housing, food and other needs; call to ask what is "
                               "offered where you live." + ("" if in_state else " Office is in Lewiston, Idaho.")),
            attributes={"wscap_counties": it.get("field_counties") or []},
            source_id=SOURCE["id"], source_url=PAGE,
            retrieved_at=meta.get("retrieved_at"), license=SOURCE["license"],
        ))
    return out
