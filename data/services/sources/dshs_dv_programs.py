"""DSHS Washington Domestic Violence Information & Referral directory: community domestic violence programs by
county (program name, city, office phone, 24-hour crisis line). No street addresses are listed or kept."""
from __future__ import annotations

import re
import time
from html.parser import HTMLParser

from lib.common import clean, http_get, norm_county, norm_phone, norm_url, read_raw, save_raw, stable_id
from lib.schema import make_record

BASE = "https://www.domesticviolenceinforeferral.org/domestic-violence-programs"
SOURCE = {
    "id": "dshs_dv_programs",
    "name": "Domestic Violence Programs by county (Washington Domestic Violence Information & Referral)",
    "publisher": "WA Department of Social and Health Services (DSHS) Domestic Violence Program",
    "url": BASE,
    "landing_url": BASE,
    "license": "Public state web page (facts: program names, cities, counties, office and crisis phone numbers). Attribute DSHS.",
    "terms_note": "DSHS's own referral site, linked from dshs.wa.gov. robots.txt asks for a 10 s crawl delay, which fetch() "
                  "honors. The page notes a listing does not mean DSHS endorses or funds the program.",
    "refresh": "No date on the list (site footer 2017); read 2026-12-05 and spot-checked against programs' own sites "
               "(DVSAS Whatcom, LifeWire phones match). Re-read quarterly.",
    "checked_on": "2026-12-05",
    "check_notes": "Programs in the directory's Tribal category are left out (a state list, not the tribes' own pages; tribal rule of 2026-12-06). Only city "
                   "and phones are kept; confidential shelter locations are never listed.",
    "status": "PASS",
}
TRIBAL_TID = "2"
CULTURAL_TID = "1"


class _Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self._row, self._cls, self._buf, self._href = [], None, None, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self._row = {}
        elif tag == "td" and self._row is not None:
            m = re.search(r"views-field-(?:field-)?([a-z-]+)", a.get("class") or "")
            self._cls, self._buf = (m.group(1) if m else None), []
        elif tag == "a" and self._cls == "title":
            self._href = a.get("href")

    def handle_endtag(self, tag):
        if tag == "td" and self._cls:
            self._row[self._cls] = clean("".join(self._buf))
            if self._cls == "title":
                self._row["href"] = self._href
            self._cls, self._href = None, None
        elif tag == "tr" and self._row is not None:
            if self._row.get("title"):
                self.rows.append(self._row)
            self._row = None

    def handle_data(self, d):
        if self._cls:
            self._buf.append(d)


def _parse(html: str) -> list[dict]:
    p = _Rows()
    p.feed(html)
    return p.rows


def fetch(raw_dir):
    for tag, tid in (("all", "All"), ("tribal", TRIBAL_TID), ("cultural", CULTURAL_TID)):
        for page in range(20):
            url = f"{BASE}?field_county_value=All&field_program_catagory_tid={tid}&page={page}"
            data = http_get(url)
            time.sleep(10)  # robots.txt Crawl-delay: 10
            if not _parse(data.decode("utf-8", errors="replace")):
                break
            save_raw(SOURCE["id"], f"{tag}_{page}.html", data, url)


def _pages(raw_dir, tag):
    out = []
    for page in range(20):
        try:
            data, meta = read_raw(raw_dir, SOURCE["id"], f"{tag}_{page}.html")
        except FileNotFoundError:
            if page == 0 and tag == "all":
                raise  # no download at all: let build.py --reuse-out keep the previous rows
            break
        out += [(r, meta) for r in _parse(data.decode("utf-8", errors="replace"))]
    return out


def _key(r):
    return (r.get("title", "").lower(), r.get("city-or-town", "").lower())


def normalize(raw_dir):
    tribal = {_key(r) for r, _ in _pages(raw_dir, "tribal")}
    cultural = {_key(r) for r, _ in _pages(raw_dir, "cultural")}
    groups = {}
    for r, meta in _pages(raw_dir, "all"):
        k = _key(r)
        if k in tribal:
            continue
        g = groups.setdefault(k, {"r": r, "meta": meta, "counties": []})
        c = norm_county(r.get("county"))
        if c and c not in g["counties"]:
            g["counties"].append(c)
    out = []
    dup_names = {n for n in (k[0] for k in groups) if sum(1 for kk in groups if kk[0] == n) > 1}
    for k, g in groups.items():
        r, meta, counties = g["r"], g["meta"], g["counties"]
        name, city = r["title"], r.get("city-or-town") or None
        crisis = [norm_phone(x) for x in re.split(r",", r.get("crisis-line") or "") if norm_phone(x)]
        office = norm_phone(r.get("office-telephone-number"))
        notes = "Community domestic violence program: advocacy, safety planning and shelter referral."
        if crisis:
            notes += " 24-hour crisis line: " + ", ".join(crisis) + "."
        if office:
            notes += f" Office: {office}."
        notes += " Shelter locations are confidential; call first."
        out.append(make_record(
            id=stable_id(SOURCE["id"], name, city),
            name=f"{name} - {city}" if k[0] in dup_names and city else name, service_tags=["domestic_violence"],
            city=city, county=counties[0] if counties else None, service_area=counties,
            phone=crisis[0] if crisis else office, url=norm_url(r.get("href")) or BASE,
            modality=["phone"] if crisis else [],
            eligibility_notes=notes,
            attributes={"office_phone": office, "crisis_lines": crisis,
                        "dshs_category": "Culturally and Community Specific" if k in cultural else None},
            source_id=SOURCE["id"], source_url=BASE,
            retrieved_at=meta.get("retrieved_at"), license=SOURCE["license"],
        ))
    return out
