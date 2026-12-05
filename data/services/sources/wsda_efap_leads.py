"""WSDA Emergency Food Assistance Program (EFAP) lead agencies: the agency in each county that passes state food
funds to local food banks and pantries. One record per lead agency, with the counties it covers."""
from __future__ import annotations

import re

from lib.common import clean, http_get, norm_county, norm_phone, norm_url, norm_zip, read_raw, save_raw, stable_id
from lib.schema import make_record
from sources.hca_nemt_brokers import _Table

PAGE = "https://agr.wa.gov/Services/Food-Access/Hunger-Relief-Agency-Hub/EFAP/EFAP-Contacts"
SOURCE = {
    "id": "wsda_efap_leads",
    "name": "EFAP lead agency contacts (county food assistance lead agencies)",
    "publisher": "WA State Department of Agriculture (WSDA)",
    "url": PAGE,
    "landing_url": PAGE,
    "license": "Public state web page (facts: agency names, addresses, phones, counties). Attribute WSDA.",
    "terms_note": "Public page; we copy the lead agency table (no email addresses).",
    "refresh": "No date on page; table read 2026-12-05 (page footer copyright 2026). Re-read quarterly.",
    "checked_on": "2026-12-05",
    "check_notes": "24 lead agencies cover 38 counties (Whitman is not listed). A lead agency may run its own food bank or only supply "
                   "local pantries, so each record says: call to find the food bank nearest you.",
    "status": "PASS",
}
FILE = "page.html"
_KING_PARTS = re.compile(r"\b(North East|South|Seattle)\b\W*(King)?\W*", re.I)


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(PAGE), PAGE)


def _counties(cell: str) -> list[str]:
    s = cell.replace("\xa0", " ")
    if re.search(r"King", s):
        return ["King"]
    return [c for c in (norm_county(x) for x in re.split(r"[,\n]", s)) if c]


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    p = _Table()
    p.feed(data.decode("utf-8", errors="replace"))
    out = []
    for row in p.rows:
        if len(row) != 4 or not clean(row[0]) or clean(row[0]) == "EFAP Lead Agency":
            continue
        names = [clean(x) for x in row[0].split("\n") if clean(x)]
        name = names[0].rstrip(",")
        if len(names) > 1 and not names[1].lower().startswith("dba"):
            name = f"{name} {names[1]}"
        dba = next((n[4:] for n in names if n.lower().startswith("dba ")), None)
        addr = [clean(x) for x in row[1].split("\n") if clean(x)]
        m = re.match(r"(.+?),\s*WA\s*(\d{5})", addr[-1] if addr else "")
        street = None if not addr or addr[0].upper().startswith("PO BOX") else addr[0]
        contact = [clean(x) for x in row[3].split("\n") if clean(x)]
        phone = next((norm_phone(x) for x in contact if re.search(r"\(\d{3}\)\s*\d{3}-\d{4}", x)), None)
        web = next((x for x in contact if "." in x and "@" not in x and not re.search(r"\d{3}-\d{4}", x)), None)
        counties = _counties(row[2])
        area_note = clean(row[2].replace("\xa0", " "))
        out.append(make_record(
            id=stable_id(SOURCE["id"], name),
            name=dba or name, org=name if dba else None,
            service_tags=["food_bank", "resource_navigation"],
            address=street, city=m.group(1) if m else None, zip=norm_zip(m.group(2)) if m else None,
            county=counties[0] if len(counties) == 1 else None, service_area=counties,
            phone=phone, url=norm_url(web) or PAGE,
            eligibility_notes=(f"County lead agency for the state Emergency Food Assistance Program (EFAP), serving "
                               f"{area_note}. It runs or supplies local food banks: call to find the food bank or pantry "
                               "nearest you."),
            attributes={"efap_service_area": area_note},
            source_id=SOURCE["id"], source_url=PAGE,
            retrieved_at=meta.get("retrieved_at"), license=SOURCE["license"],
        ))
    return out
