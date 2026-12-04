"""HCA Apple Health nonemergency transportation brokers, one record per county."""
from __future__ import annotations

import re
from html.parser import HTMLParser

from lib.common import clean, http_get, norm_county, norm_phone, read_raw, save_raw, stable_id
from lib.schema import make_record, prog

PAGE = ("https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/"
        "transportation-services-nonemergency")
SOURCE = {
    "id": "hca_nemt_brokers",
    "name": "Transportation broker directory (Apple Health nonemergency transportation)",
    "publisher": "WA Health Care Authority",
    "url": PAGE,
    "landing_url": PAGE,
    "license": "Public state web page (facts: broker names and phones). Attribute WA HCA.",
    "terms_note": "Public consumer page; we republish the county -> broker table only.",
    "refresh": "No date on page; table read 2026-12-04.",
    "checked_on": "2026-12-04",
    "check_notes": "Table 'Broker listing by county' has 40 rows (Mason split North/South, merged into one Mason record). Eligibility on page: "
                   "ProviderOne card, no other way to get there, covered appointment; call 7-14 days ahead.",
    "status": "PASS",
}
FILE = "page.html"


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(PAGE), PAGE)


class _Table(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self._row, self._cell, self._in = [], None, None, False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell, self._in = [], True
        elif tag == "br" and self._in:
            self._cell.append("\n")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._in:
            self._row.append("".join(self._cell))
            self._in = False
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None

    def handle_data(self, d):
        if self._in:
            self._cell.append(d)


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    p = _Table()
    p.feed(data.decode("utf-8", errors="replace"))
    by_county = {}
    for row in p.rows:
        if len(row) < 3:
            continue
        m = re.match(r"\s*([A-Za-z .]+?)\s*(?:\((North|South)\))?\s*$", row[0] or "")
        county = norm_county(m.group(1)) if m else None
        if not county:
            continue
        part = m.group(2)
        broker = clean(row[1])
        phones = [clean(x) for x in (row[2] or "").split("\n") if clean(x)]
        tty = next((x for x in phones if "TTY" in x.upper()), None)
        main = [x for x in phones if "TTY" not in x.upper() and "cancel" not in x.lower()]
        phones_fmt = [norm_phone(x) or x for x in main]
        if county in by_county:  # e.g. Mason (North) / Mason (South): merge into one county record
            rec = by_county[county]
            rec["attributes"]["county_part"] += f"; {part}"
            rec["attributes"]["all_phones"] += [x for x in phones_fmt if x not in rec["attributes"]["all_phones"]]
            continue
        by_county[county] = make_record(
            id=stable_id(SOURCE["id"], county),
            name=broker,
            service_tags=["nemt_broker"],
            programs=[prog("apple_health_rides", "delivers")],
            county=county, service_area=[county],
            phone=norm_phone(main[0]) if main else None,
            url=PAGE,
            eligibility_notes="For Apple Health clients with no other way to a covered appointment. Call 7-14 days ahead.",
            attributes={"county_part": part or "", "all_phones": phones_fmt,
                        "tty": tty, "fax": clean(row[3]) if len(row) > 3 else None},
            source_id=SOURCE["id"],
            source_url=PAGE,
            retrieved_at=meta.get("retrieved_at"),
            license=SOURCE["license"],
        )
    return list(by_county.values())
