"""WA Commerce: Family and Adult Coordinated Entry Access Points (xlsx on Commerce's Box)."""
from __future__ import annotations

import re
import zipfile
import io
import xml.etree.ElementTree as ET

from lib.common import (clean, http_get, norm_county, norm_phone, norm_url, read_raw, save_raw,
                        stable_id)
from lib.schema import make_record, prog

SHARE = "https://deptofcommerce.app.box.com/v/CEAccessPoints"
# Box public download for the shared link. If Commerce replaces the file, the file_id changes:
# open SHARE in a browser, click Download, and update FILE_ID from the URL.
FILE_ID = "99987709866"
DOWNLOAD = ("https://deptofcommerce.app.box.com/index.php?rm=box_download_shared_file"
            f"&vanity_name=CEAccessPoints&file_id=f_{FILE_ID}")
SOURCE = {
    "id": "commerce_coordinated_entry",
    "name": "Family and Adult Coordinated Entry Access Points for People Experiencing Homelessness",
    "publisher": "WA Department of Commerce",
    "url": DOWNLOAD,
    "landing_url": "https://www.commerce.wa.gov/permanent-supportive-housing/ (link 'View Local Coordinated Entry Sites' -> " + SHARE + ")",
    "license": "Public state publication (facts: agency names, addresses, phones). Attribute WA Commerce.",
    "terms_note": "Commerce conditions of use restrict posting infringing or commercial material; no bar on "
                  "reusing this public referral list. We republish facts only, non-commercially, with attribution.",
    "refresh": "File 'WA Coordinated Entry Access Points - 10.9.26.xlsx', sheet dated October 2026.",
    "checked_on": "2026-12-04",
    "check_notes": "~90 access points across all 39 counties; '*' marks DSHS HEN-referral agencies. "
                   "Note: the engine's commerce-coordinated-entry link (?p=74544) now returns 404; use the landing URL above.",
    "status": "PASS (caveat)",
}
FILE = "ce_access_points.xlsx"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def fetch(raw_dir):
    data = http_get(DOWNLOAD)
    if data[:2] != b"PK":
        raise RuntimeError("Coordinated entry download is not an xlsx; the Box file_id probably changed (see FILE_ID).")
    save_raw(SOURCE["id"], FILE, data, DOWNLOAD)


def read_xlsx_rows(data: bytes):
    """Minimal xlsx reader (first sheet) -> list of {column_letter: text}."""
    z = zipfile.ZipFile(io.BytesIO(data))
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter("{%s}row" % NS["m"]):
        cells = {}
        for c in row.findall("m:c", NS):
            col = re.sub(r"\d+", "", c.get("r"))
            v = c.find("m:v", NS)
            val = v.text if v is not None else ""
            if c.get("t") == "s":
                val = ss[int(val)]
            elif c.get("t") == "inlineStr":
                val = "".join(t.text or "" for t in c.iter("{%s}t" % NS["m"]))
            cells[col] = val
        rows.append(cells)
    return rows


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    rows = read_xlsx_rows(data)
    hdr = next(i for i, r in enumerate(rows) if (clean(r.get("B")) or "").lower().startswith("county"))
    out, county = [], None
    for r in rows[hdr + 1:]:
        c = norm_county(r.get("B"))
        if c:
            county = c
        agency = clean(r.get("C"))
        if not county or not agency:
            continue
        hen = "*" in agency
        agency = clean(agency.replace("*", ""))
        loc = clean(r.get("D"))
        address = city = None
        if loc:
            parts = [p.strip() for p in loc.split(",") if p.strip()]
            parts = [p for p in parts if p.upper() not in ("WA", "WASHINGTON")]
            if len(parts) >= 2 and re.search(r"\d", parts[0]):
                address, city = ", ".join(parts[:-1]), parts[-1]
            else:
                address = loc
        out.append(make_record(
            id=stable_id(SOURCE["id"], county, agency, loc),
            name=agency,
            service_tags=["coordinated_entry"],
            programs=[prog("housing_coordinated_entry", "delivers")],
            address=address, city=city, county=county, service_area=[county],
            phone=norm_phone(r.get("E")),
            url=norm_url(r.get("F")),
            attributes={"hen_referral_agency": hen, "location_text": loc},
            source_id=SOURCE["id"],
            source_url=SHARE,
            retrieved_at=meta.get("retrieved_at"),
            source_updated_at="2026-10-09",
            license=SOURCE["license"],
        ))
    return out
