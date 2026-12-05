"""Build quality ratings for services in the WA services database (separate table, keyed by service id).

Only official, reusable ratings are included (see SOURCES.md). Review text from Google, Yelp, Reddit,
GreatNonprofits, BBB, Charity Navigator or Candid is never stored here.

    python3 data/services/ratings/build_ratings.py            # reads out/services.json + snapshots/
    python3 -m unittest discover -s data/services/ratings/tests

Outputs in data/services/ratings/out/: org_ratings.csv, org_ratings.json, ratings.sqlite
(tables org_ratings, rating_sources, rejected_rating_sources). Attach it to services.sqlite with
    ATTACH 'data/services/ratings/out/ratings.sqlite' AS r;
    SELECT s.name, o.label FROM services s JOIN r.org_ratings o ON o.service_id = s.id;
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAP = HERE / "snapshots"
SERVICES_JSON = HERE.parent / "out" / "services.json"
OUT = HERE / "out"

SOURCES = [
    {
        "id": "hrsa_chqr",
        "name": "Community Health Quality Recognition (CHQR) badges, 2026 (WA awardees)",
        "publisher": "HRSA Bureau of Primary Health Care (U.S. Dept. of Health and Human Services)",
        "url": "https://data.hrsa.gov/DataDownload/StaticDocuments/CHQR_Badge_Data.xlsx",
        "landing_url": "https://data.hrsa.gov/topics/health-centers/chqr",
        "license": "Public domain (U.S. federal government work)",
        "as_of": "2026 badges (dashboard 'Data as of 12/31/2025'; sheet '2026 CHQR Data')",
        "checked_on": "2026-12-05",
        "applies_to": "hrsa_health_centers rows (all 443 WA sites), matched by HRSA grant number via the site file's Health Center Name",
        "caveat": "Badges are earned by the whole health center organization (grantee), not by each clinic site.",
    },
    {
        "id": "hrsa_uds_prenatal",
        "name": "Uniform Data System 2025, Table 6B: prenatal care patients and early entry into prenatal care (WA awardees)",
        "publisher": "HRSA Bureau of Primary Health Care (U.S. Dept. of Health and Human Services)",
        "url": "https://data.hrsa.gov/DataDownload/StaticDocuments/H80-2025.xlsx",
        "landing_url": "https://data.hrsa.gov/data/download?titleFilter=Uniform+Data+System",
        "license": "Public domain; released free to the public under FOIA (5 U.S.C. 552(a)(2)(D)). "
                   "HRSA's usage note: any reprocessing is the user's responsibility.",
        "as_of": "Calendar year 2025 UDS (download page 'Updated: 7/30/2026')",
        "checked_on": "2026-12-05",
        "applies_to": "hrsa_health_centers rows, matched by grant number",
        "caveat": "Organization-wide, not per site. HRSA shows small counts as '--'; when a needed cell is "
                  "suppressed we give only a lower bound.",
    },
    {
        "id": "dcyf_early_achievers",
        "name": "DCYF Early Achievers participation and rating (fields eaparticipation, earating)",
        "publisher": "WA Department of Children, Youth, and Families (via data.wa.gov)",
        "url": "https://data.wa.gov/resource/was8-3ni8.json?$select=famlinkid,wacompassid,eaparticipation,earating",
        "landing_url": "https://data.wa.gov/d/was8-3ni8",
        "license": "data.wa.gov open data (free to use for most any purpose); same dataset already used by dcyf_child_care",
        "as_of": "Rows updated 2026-11-06 (posted monthly)",
        "checked_on": "2026-12-05",
        "applies_to": "dcyf_child_care rows, matched by famlinkid (the record's source_record_id). UNUSED since PR 52 removed those rows; kept in case they return.",
        "caveat": "Early Achievers is Washington's child care quality rating system. Levels 3 to 5 are earned "
                  "through an on-site assessment; Level 2 means the provider is in quality improvement. "
                  "'3+' is DCYF's own label in the file. Not being enrolled says nothing about quality.",
    },
]

# Checked and NOT used. Keep so nobody re-adds them by accident.
REJECTED = [
    {"name": "GreatNonprofits reviews", "url": "https://greatnonprofits.org/pages/terms-of-service",
     "reason": "Terms (updated 2023-01-01) allow noncommercial personal use only and forbid scraping, copying, "
               "distributing or publicly displaying site content without written consent. Its partner API "
               "terms and price are not public (contact sales). Link out only."},
    {"name": "Charity Navigator website ratings", "url": "https://www.charitynavigator.org/about-us/financials-and-policies/terms-of-use/",
     "reason": "Terms (updated 2022-11-01) forbid data mining/robots and republishing without written consent."},
    {"name": "Charity Navigator API", "url": "https://www.charitynavigator.org/products-and-services/graphql-api/api-terms-of-use/",
     "reason": "Allowed to display and cache ratings with 'Powered by Charity Navigator' attribution, but needs a "
               "registered key on a monthly paid pricing tier (terms updated October 2026). Needs Isaac to sign "
               "up; not done. Ratings cover IRS-registered charities only, so most of our government sites would get nothing."},
    {"name": "Candid (GuideStar) profiles and Seals of Transparency", "url": "https://developer.candid.org/page/candid-api-terms-of-service",
     "reason": "API terms (updated 2026-09-07) forbid storing, copying or republishing Candid data and building a "
               "database from it, except internal use; display needs a user agreement and 'Powered by Candid'. "
               "A free API tier exists but its terms still forbid a stored table. Seals measure transparency, not service quality."},
    {"name": "BBB ratings and reviews", "url": "https://www.bbb.org/terms-of-use",
     "reason": "Site terms: personal, non-commercial use only, no republication or aggregation. BBB API "
               "(developer.bbb.org) needs approved registration and a paid subscription, and complaints/reviews "
               "are internal use only."},
    {"name": "Google, Yelp, Facebook, Reddit reviews", "url": "",
     "reason": "Settled earlier (DECISIONS.md 2026-12-04): links only, via services.review_links. No text stored."},
    {"name": "DCYF Child Care Check inspection and complaint reports", "url": "https://dcyf.wa.gov/services/earlylearning-childcare/child-care-check",
     "reason": "Official, but no open dataset: reports are per-provider web pages only. Not scraped. "
               "A navigator can look a provider up there."},
]

# Per-row fields. Publisher, license, caveat and link live once per source in rating_sources (join on source_id).
FIELDS = ["service_id", "service_name", "source_id", "rating_type", "label", "value", "details", "as_of"]


def _num(x):
    x = (x or "").strip()
    if x in ("", "-", "--"):
        return None
    return int(float(x))


def load_hrsa():
    """grant -> dict with badges and prenatal numbers; plus site-file name -> grant."""
    by_grant = {}
    with open(SNAP / "hrsa_wa_uds2025_chqr2026.tsv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            by_grant[r["grant"]] = r
    name_to_grant = {}
    with open(SNAP / "hrsa_wa_site_file_names.tsv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            name_to_grant[" ".join(r["site_file_health_center_name"].upper().split())] = r["grant"]
    return by_grant, name_to_grant


def prenatal(r):
    """Early entry into prenatal care, HRSA's definition: (line 7a + 7b) / line 6."""
    total, a, b = _num(r["L6"]), _num(r["L7a"]), _num(r["L7b"])
    out = {"prenatal_patients": total, "referral_only": r["ref_only"] == "True",
           "first_trimester_at_center": a, "first_trimester_elsewhere": b}
    if total and a is not None and b is not None:
        out["early_entry_pct"] = round(100 * (a + b) / total, 1)
    elif total and a is not None:
        out["early_entry_pct_at_least"] = round(100 * a / total, 1)
    return out


def hrsa_rows(svc, by_grant, name_to_grant):
    g = name_to_grant.get(" ".join((svc.get("org") or "").upper().split()))
    r = by_grant.get(g) if g else None
    if not r:
        return []
    chqr, uds = SOURCES[0], SOURCES[1]
    rows = []
    badges = [b for b in r["badges"].split(";") if b]
    rows.append(dict(
        rating_type="hrsa_quality_badges",
        label=("HRSA quality badges 2026: " + "; ".join(badges)) if badges else "HRSA quality badges 2026: none earned",
        value=len(badges), details={"grant": g, "grantee": r["name"], "badges": badges},
        as_of=chqr["as_of"], source_url=chqr["landing_url"], publisher=chqr["publisher"],
        caveat=chqr["caveat"], source_id=chqr["id"]))
    p = prenatal(r)
    if p["referral_only"]:
        lab = "Prenatal care by referral only (HRSA UDS 2025)"
    elif p["prenatal_patients"] is None:
        lab = None
    elif "early_entry_pct" in p:
        lab = f"Prenatal care: {p['prenatal_patients']:,} patients in 2025; {p['early_entry_pct']}% started in the first trimester"
    elif "early_entry_pct_at_least" in p:
        lab = (f"Prenatal care: {p['prenatal_patients']:,} patients in 2025; at least "
               f"{p['early_entry_pct_at_least']}% started in the first trimester")
    else:
        lab = f"Prenatal care: {p['prenatal_patients']:,} patients in 2025"
    if lab:
        rows.append(dict(
            rating_type="hrsa_prenatal_early_entry", label=lab,
            value=p.get("early_entry_pct", p.get("early_entry_pct_at_least")),
            details={"grant": g, **p}, as_of=uds["as_of"], source_url=uds["landing_url"],
            publisher=uds["publisher"], caveat=uds["caveat"], source_id=uds["id"]))
    return rows


def load_ea():
    with open(SNAP / "dcyf_early_achievers_2026-11-06.csv", newline="", encoding="utf-8") as f:
        return {r["famlinkid"]: r for r in csv.DictReader(f)}


def ea_rows(svc, ea):
    r = ea.get(svc.get("source_record_id") or "")
    if not r:
        return []
    s = SOURCES[2]
    lvl = r["ea_rating"]
    label = f"Early Achievers Level {lvl} (DCYF)" if lvl else "Enrolled in Early Achievers; no rating in the DCYF file"
    return [dict(rating_type="early_achievers", label=label, value=lvl or None,
                 details={"famlinkid": r["famlinkid"], "participation": r["ea_participation"], "rating": lvl or None},
                 as_of=s["as_of"], source_url=s["landing_url"], publisher=s["publisher"], caveat=s["caveat"],
                 source_id=s["id"])]


def build(services):
    by_grant, name_to_grant = load_hrsa()
    ea = load_ea()
    out = []
    for svc in services:
        rows = []
        if svc.get("source_id") == "hrsa_health_centers":
            rows = hrsa_rows(svc, by_grant, name_to_grant)
        elif svc.get("source_id") == "dcyf_child_care":
            rows = ea_rows(svc, ea)
        for r in rows:
            r["service_id"], r["service_name"] = svc["id"], svc.get("name")
            out.append(r)
    return out


def write(rows, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "org_ratings.json").write_text(json.dumps([{k: r.get(k) for k in FIELDS} for r in rows], indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(out_dir / "org_ratings.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({**{k: r.get(k) for k in FIELDS}, "details": json.dumps(r["details"], ensure_ascii=False)})
    db = out_dir / "ratings.sqlite"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.execute(f"CREATE TABLE org_ratings ({', '.join(FIELDS)})")
    con.executemany(f"INSERT INTO org_ratings VALUES ({','.join('?' * len(FIELDS))})",
                    [[json.dumps(r[k]) if k == "details" else r.get(k) for k in FIELDS] for r in rows])
    con.execute("CREATE INDEX idx_org_ratings_service ON org_ratings(service_id)")
    keys = ["id", "name", "publisher", "url", "landing_url", "license", "as_of", "checked_on", "applies_to", "caveat"]
    con.execute(f"CREATE TABLE rating_sources ({', '.join(keys)})")
    con.executemany(f"INSERT INTO rating_sources VALUES ({','.join('?' * len(keys))})",
                    [[s[k] for k in keys] for s in SOURCES])
    con.execute("CREATE TABLE rejected_rating_sources (name, url, reason)")
    con.executemany("INSERT INTO rejected_rating_sources VALUES (?,?,?)", [[r["name"], r["url"], r["reason"]] for r in REJECTED])
    con.commit()
    con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--services", type=Path, default=SERVICES_JSON)
    ap.add_argument("--out-dir", type=Path, default=OUT)
    a = ap.parse_args(argv)
    services = json.loads(a.services.read_text(encoding="utf-8"))
    rows = build(services)
    write(rows, a.out_dir)
    from collections import Counter
    for k, v in sorted(Counter(r["rating_type"] for r in rows).items()):
        print(f"{k:28} {v:>5}")
    print(f"total rating rows: {len(rows)}  out: {a.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
