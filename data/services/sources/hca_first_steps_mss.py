"""HCA First Steps Maternity Support Services (MSS) / Infant Case Management (ICM) provider directory, by county."""
from __future__ import annotations

import html
import re

from lib.common import clean, http_get, norm_county, norm_phone, norm_zip, read_raw, save_raw, stable_id
from lib.schema import make_record, prog

PAGE = ("https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/"
        "first-steps-mss-and-icm-provider-directory")
SOURCE = {
    "id": "hca_first_steps_mss",
    "name": "First Steps MSS and ICM provider directory (Apple Health pregnancy and infant support)",
    "publisher": "WA Health Care Authority",
    "url": PAGE,
    "landing_url": PAGE,
    "license": "Public state web page (facts: provider names, addresses, phones). Attribute WA HCA.",
    "terms_note": "Public consumer page; we republish the county provider list only (no fax numbers).",
    "refresh": "No date on page; list read 2026-12-05. Re-read monthly.",
    "checked_on": "2026-12-05",
    "check_notes": "Provider entries under county headings (some headings omit the word County). Each says where it serves (office, home, "
                   "alternate locations, telehealth) and whether it offers MSS, ICM or both. The page says clients may "
                   "choose any provider. Eligibility (HCA First Steps enhanced services page): MSS for people who are "
                   "pregnant or up to 60 days postpartum and receiving Apple Health; ICM after MSS ends, up to the "
                   "baby's first birthday.",
    "status": "PASS",
}
FILE = "page.html"
_DROP = re.compile(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", re.S | re.I)


def fetch(raw_dir):
    save_raw(SOURCE["id"], FILE, http_get(PAGE), PAGE)


def _lines(raw: str) -> list[str]:
    t = _DROP.sub(" ", raw)
    t = re.sub(r"<(br|p|li|h\d|div|tr)[^>]*>", "\n", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [re.sub(r"[ \t\xa0]+", " ", x).strip() for x in t.splitlines() if x.strip()]


def _address(lines):
    a = clean(" ".join(lines))
    if not a or a.lower().startswith("no physical"):
        return None, None, None
    a = re.sub(r"(\d) (st|nd|rd|th)\b", r"\1\2", a)  # '323 E 6 th St' -> '323 E 6th St'
    m = re.search(r"^(.*?),\s*([A-Za-z .]+?),?\s*WA,?\s*(\d{5})\s*$", a)
    if m:
        return clean(m.group(1)), clean(m.group(2)), m.group(3)
    m = re.search(r"(\d{5})\s*$", a)  # no comma before the city: keep the street line whole, city unknown
    return clean(re.sub(r",?\s*WA,?\s*\d{5}\s*$", "", a)), None, m.group(1) if m else None


def normalize(raw_dir):
    data, meta = read_raw(raw_dir, SOURCE["id"], FILE)
    lines = _lines(data.decode("utf-8", errors="replace"))
    start = next(i for i, x in enumerate(lines) if x.startswith("Below is a list of providers by county"))
    out, county, block = [], None, []
    for x in lines[start + 1:]:
        m = re.fullmatch(r"([A-Za-z ]+?)(?: County)?", x)  # headings are 'Adams County' or bare 'Whatcom'
        if m and not block and norm_county(m.group(1)) and (x.endswith(" County") or county):
            county, block = norm_county(m.group(1)), []
            continue
        if county is None:
            continue
        block.append(x)
        if not x.startswith("Provides "):
            if len(block) > 8:  # left the list (footer): stop
                break
            continue
        name = block[0]
        ph = next((i for i, y in enumerate(block) if y.startswith("Phone:")), None)
        phone = norm_phone(block[ph].split(":", 1)[1]) if ph is not None else None
        street, city, zp = _address(block[1:ph] if ph else [])
        what = x
        services = [s for s in ("MSS", "ICM") if re.search(rf"\b{s}\b", what.split(" services")[0])]
        settings = [k for k, w in (("office", "office"), ("home", "home"), ("alternate locations", "alternate"),
                                   ("telehealth", "telehealth")) if w in what.split("; also")[0]]
        tags = ["pregnant_postpartum_program"] if "MSS" in services else []
        tags += ["parenting_support"] if "ICM" in services else []
        programs = [prog("first_steps", "delivers")]
        org = clean(re.split(r"\s+[–-]\s+", name)[0])
        out.append(make_record(
            id=stable_id(SOURCE["id"], county, name, street),
            name=clean(name), org=org if org != clean(name) else None,
            service_tags=tags + ["resource_navigation"],
            programs=programs,
            address=street, city=city, zip=norm_zip(zp), county=county, service_area=[county],
            phone=phone, url=PAGE,
            eligibility_notes=("First Steps " + " and ".join(
                {"MSS": "Maternity Support Services (pregnant or up to 60 days postpartum)",
                 "ICM": "Infant Case Management (after MSS ends, to the baby's first birthday)"}[s] for s in services)
                + " for people with Apple Health. " + what),
            attributes={"first_steps_services": services, "service_settings": settings,
                        "mss_groups": "group services" in what},
            source_id=SOURCE["id"], source_url=PAGE,
            retrieved_at=meta.get("retrieved_at"), license=SOURCE["license"],
        ))
        block = []
    return out
