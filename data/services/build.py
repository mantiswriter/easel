#!/usr/bin/env python3
"""Build the WA local services database.

    python3 data/services/build.py --fetch          # download every source, then build
    python3 data/services/build.py                  # rebuild from the raw/ cache only
    python3 data/services/build.py --only hrsa_health_centers,doh_wic_clinics --fetch
    python3 data/services/build.py --raw-dir data/services/tests/fixtures --out-dir /tmp/out

Outputs (in --out-dir, default data/services/out/):
    services.sqlite      tables: services, service_tags, service_programs, service_areas, sources,
                         build_issues, possible_duplicates, build_info; view services_for_county
    services.json        list of records (the common schema in lib/schema.py)
    services.csv         same, flattened (lists joined with ';', dicts as JSON)
    build_report.json    counts per source, issues, fetch errors
Also rewrites data/services/SOURCES.md from the source registry and the last build counts.
Standard library only (Python 3.8+).
"""
from __future__ import annotations

import argparse
import csv
import importlib
import json
import sqlite3
import sys
import traceback
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib.common import OUT_DIR, RAW_DIR, WA_COUNTIES, now_iso, review_links  # noqa: E402
from lib import referrals as referrals_lib  # noqa: E402
from lib import burden as burden_lib  # noqa: E402
from lib import evidence as evidence_lib  # noqa: E402
from lib.enrich import enrich  # noqa: E402
from lib import audit as audit_lib  # noqa: E402
from lib.schema import FIELDS, make_record  # noqa: E402
from lib.taxonomy import PROGRAM_IDS, PROGRAM_RELATIONS, SERVICE_TAGS  # noqa: E402
from lib.validate import find_possible_duplicates, infer_counties, validate  # noqa: E402
from sources import ORDER, REJECTED  # noqa: E402

LIST_FIELDS = ("service_tags", "service_area", "languages", "modality", "fit_tags", "culturally_specific_for",
               "populations_served", "access_badges")


def load_sources(only=None):
    names = [n for n in ORDER if not only or n in only]
    missing = set(only or []) - set(ORDER)
    if missing:
        sys.exit(f"unknown source(s): {', '.join(sorted(missing))}. Known: {', '.join(ORDER)}")
    return [(n, importlib.import_module(f"sources.{n}")) for n in names]


def write_sqlite(path, records, issues, dups, sources, info, referrals=()):
    if path.exists():
        path.unlink()
    db = sqlite3.connect(path)
    cols = [f for f in FIELDS if f not in ("service_tags", "programs")]
    db.executescript("""
    CREATE TABLE services (%s, PRIMARY KEY (id));
    CREATE TABLE service_tags (service_id TEXT, tag TEXT);
    CREATE TABLE service_programs (service_id TEXT, program_id TEXT, relation TEXT);
    CREATE TABLE service_areas (service_id TEXT, area TEXT);
    CREATE TABLE tags (tag TEXT PRIMARY KEY, description TEXT);
    CREATE TABLE program_relations (relation TEXT PRIMARY KEY, description TEXT);
    CREATE TABLE sources (id TEXT PRIMARY KEY, name TEXT, publisher TEXT, url TEXT, landing_url TEXT,
        license TEXT, terms_note TEXT, refresh TEXT, checked_on TEXT, check_notes TEXT, status TEXT,
        record_count INTEGER, build_status TEXT);
    CREATE TABLE build_issues (service_id TEXT, source_id TEXT, level TEXT, code TEXT, message TEXT);
    CREATE TABLE possible_duplicates (service_id_a TEXT, service_id_b TEXT, same_source INTEGER, reason TEXT);
    CREATE TABLE build_info (key TEXT PRIMARY KEY, value TEXT);
    CREATE TABLE counties (county TEXT PRIMARY KEY);
    CREATE INDEX ix_services_county ON services(county);
    CREATE INDEX ix_services_zip ON services(zip);
    CREATE INDEX ix_tags ON service_tags(tag);
    CREATE INDEX ix_programs ON service_programs(program_id);
    CREATE INDEX ix_areas ON service_areas(area);
    -- Everything relevant to one county: sited there, serving it, or statewide.
    -- SELECT * FROM services_for_county WHERE for_county = 'King';
    CREATE VIEW services_for_county AS
        SELECT s.county AS for_county, s.* FROM services s WHERE s.county IS NOT NULL
        UNION
        SELECT a.area AS for_county, s.* FROM services s JOIN service_areas a ON a.service_id = s.id
        WHERE a.area <> 'statewide'
        UNION
        SELECT c.county AS for_county, s.* FROM services s JOIN service_areas a ON a.service_id = s.id
        CROSS JOIN counties c WHERE a.area = 'statewide';
    """ % ", ".join(f"{c} {'REAL' if FIELDS[c][0] == 'float' else 'INTEGER' if FIELDS[c][0] == 'int' else 'TEXT'}" for c in cols))
    for r in records:
        row = []
        for c in cols:
            v = r[c]
            if isinstance(v, (list, dict)):
                v = json.dumps(v, ensure_ascii=False)
            elif isinstance(v, bool):
                v = int(v)
            row.append(v)
        db.execute(f"INSERT INTO services ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})", row)
        db.executemany("INSERT INTO service_tags VALUES (?, ?)", [(r["id"], t) for t in r["service_tags"]])
        db.executemany("INSERT INTO service_programs VALUES (?, ?, ?)",
                       [(r["id"], p["program_id"], p["relation"]) for p in r["programs"]])
        db.executemany("INSERT INTO service_areas VALUES (?, ?)", [(r["id"], a) for a in r["service_area"]])
    db.executemany("INSERT INTO tags VALUES (?, ?)", SERVICE_TAGS.items())
    db.executemany("INSERT INTO counties VALUES (?)", [(c,) for c in WA_COUNTIES])
    db.executemany("INSERT INTO program_relations VALUES (?, ?)", PROGRAM_RELATIONS.items())
    for s in sources:
        db.execute("INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   [s.get(k) for k in ("id", "name", "publisher", "url", "landing_url", "license", "terms_note",
                                       "refresh", "checked_on", "check_notes", "status", "record_count",
                                       "build_status")])
    db.executemany("INSERT INTO build_issues VALUES (?,?,?,?,?)",
                   [(i["service_id"], i["source_id"], i["level"], i["code"], i["message"]) for i in issues])
    db.executemany("INSERT INTO possible_duplicates VALUES (?,?,?,?)",
                   [(d["service_id_a"], d["service_id_b"], int(d["same_source"]), d["reason"]) for d in dups])
    db.executemany("INSERT INTO build_info VALUES (?, ?)", [(k, str(v)) for k, v in info.items()])
    db.executescript(referrals_lib.SQL)
    db.executemany(f"INSERT INTO referrals VALUES ({', '.join('?' * len(referrals_lib.FIELDS))})",
                   [[r[k] for k in referrals_lib.FIELDS] for r in referrals])
    db.commit()
    db.close()


def write_csv(path, records):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(FIELDS))
        w.writeheader()
        for r in records:
            row = dict(r)
            for k in LIST_FIELDS:
                row[k] = ";".join(r[k])
            row["programs"] = ";".join(f"{p['program_id']}:{p['relation']}" for p in r["programs"])
            for k in ("attributes", "review_links", "evidence", "burden_inputs"):
                row[k] = json.dumps(r[k], ensure_ascii=False, sort_keys=True)
            w.writerow(row)


def write_sources_md(path, sources):
    lines = [
        "# WA local services: source list",
        "",
        "Generated by `build.py` from the source modules in `sources/` (edit those, not this file).",
        "Every source was checked for: official publisher, currency, terms that allow reuse, and that it says what we use it for.",
        "WA 211 data is excluded (terms forbid reuse); linking people to wa211.org is fine.",
        "",
        "| Source | Publisher | Status | Records (last build) | Checked | License / terms | Currency |",
        "|---|---|---|---|---|---|---|",
    ]
    for s in sources:
        lines.append(f"| [`{s['id']}`]({s['landing_url'].split(' ')[0]}) {s['name']} | {s['publisher']} | **{s['status']}** | "
                     f"{s.get('record_count', 'not built')} {('(' + s['build_status'] + ')') if s.get('build_status') not in (None, 'ok') else ''} | "
                     f"{s['checked_on']} | {s['license']} | {s['refresh']} |")
    lines += ["", "## What each check found", ""]
    for s in sources:
        lines += [f"- **`{s['id']}`**: {s['check_notes']} Terms: {s['terms_note']} Data URL: {s['url']}"]
    lines += ["", "## Rejected or pending", "", "| Source | Why not |", "|---|---|"]
    lines += [f"| [{r['name']}]({r['url']}) | {r['reason']} |" for r in REJECTED]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true", help="download sources before building")
    ap.add_argument("--only", help="comma-separated source ids")
    ap.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--referrals", type=Path, default=None,
                    help="referral follow-up CSV (lib/referrals.py FIELDS); its feedback_note fills community_feedback. "
                         "The published build passes none, so no synthetic notes leak into real outputs")
    ap.add_argument("--evidence", type=Path, default=HERE / "evidence" / "characteristics.jsonl",
                    help="verified characteristic claims (see lib/evidence.py)")
    ap.add_argument("--reuse-out", action="store_true",
                    help="for a source with no raw cache, reuse its records from the previous out/services.json "
                         "(lets a machine without the raw downloads rebuild after a schema or curated change)")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any record fails validation or a source fails")
    ap.add_argument("--no-sources-md", action="store_true", help="don't rewrite SOURCES.md")
    ap.add_argument("--sources-md-only", action="store_true", help="only regenerate SOURCES.md from the registry")
    a = ap.parse_args(argv)
    only = [s.strip() for s in a.only.split(",")] if a.only else None
    if a.sources_md_only:
        write_sources_md(HERE / "SOURCES.md", [dict(m.SOURCE) for _, m in load_sources()])
        return 0

    import lib.common as common
    common.RAW_DIR = a.raw_dir
    a.out_dir.mkdir(parents=True, exist_ok=True)

    previous = defaultdict(list)
    if a.reuse_out and (a.out_dir / "services.json").exists():
        for r in json.loads((a.out_dir / "services.json").read_text()):
            previous[r["source_id"]].append(r)

    records, src_rows, fetch_errors = [], [], {}
    for name, mod in load_sources(only):
        meta = dict(mod.SOURCE)
        if a.fetch:
            try:
                print(f"fetch  {name} ...", flush=True)
                mod.fetch(a.raw_dir)
            except Exception as e:  # keep going; report at the end
                fetch_errors[name] = f"{type(e).__name__}: {e}"
                print(f"  FETCH FAILED: {fetch_errors[name]}", file=sys.stderr)
        try:
            recs = mod.normalize(a.raw_dir)
            meta["build_status"] = "ok" if name not in fetch_errors else "fetch failed; used cached raw"
        except FileNotFoundError as e:
            if previous.get(name):
                derived = ("sector", "review_links", "community_feedback", "cost",
                           "accepts_apple_health", "evidence", "access_badges", "burden_score", "burden_inputs",
                           "populations_served", "eligibility_requirements")  # recomputed below
                recs = [make_record(**{k: v for k, v in r.items() if k in FIELDS and k not in derived})
                        for r in map(evidence_lib.strip_applied, previous[name])]
                meta["build_status"] = "reused previous build"
            else:
                recs, meta["build_status"] = [], "no raw data"
                print(f"  skip {name}: {e}", file=sys.stderr)
        except Exception as e:
            recs, meta["build_status"] = [], f"normalize error: {e}"
            traceback.print_exc()
        for r in recs:  # say where every row came from, in words
            r["source_name"] = r.get("source_name") or meta["name"]
            r["source_publisher"] = r.get("source_publisher") or meta["publisher"]
            r["sector"] = r.get("sector") or meta.get("sector")
            r["review_links"] = r.get("review_links") or review_links(r.get("name"), r.get("city"))
            enrich(r)
        meta["normalized"] = len(recs)
        records += recs
        src_rows.append(meta)

    refs, ref_problems = referrals_lib.load(a.referrals)
    for p in ref_problems:
        print(f"  referrals: {p}", file=sys.stderr)
    fb = referrals_lib.feedback_by_service(refs)
    for r in records:
        r["community_feedback"] = r.get("community_feedback") or fb.get(r["id"])

    COVER = ("cost", "access_mode", "id_required", "languages", "populations_served", "eligibility_requirements",
             "hours", "fit_tags", "waitlist_status")
    cov_before = {f: sum(1 for r in records if r.get(f)) for f in COVER}
    ev_report = evidence_lib.apply(records, evidence_lib.load(a.evidence))
    cov_after = {f: sum(1 for r in records if r.get(f)) for f in COVER}
    audit_report = audit_lib.apply(records)  # round 24: closed sites removed, true duplicates merged
    for r in records:
        burden_lib.apply(r)

    infer_counties(records)
    kept, issues = validate(records)
    dups = find_possible_duplicates(kept)
    kept_by_src = Counter(r["source_id"] for r in kept)
    for s in src_rows:
        s["record_count"] = kept_by_src.get(s["id"], 0)

    info = {"built_at": now_iso(), "record_count": len(kept), "sources": ",".join(s["id"] for s in src_rows)}
    write_sqlite(a.out_dir / "services.sqlite", kept, issues, dups, src_rows, info, refs)
    (a.out_dir / "services.json").write_text(json.dumps(kept, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    write_csv(a.out_dir / "services.csv", kept)

    lvl = Counter((i["source_id"], i["level"]) for i in issues)
    codes = Counter((i["level"], i["code"]) for i in issues)
    report = {
        "built_at": info["built_at"],
        "total_records": len(kept),
        "per_source": [{"id": s["id"], "status": s["status"], "build_status": s["build_status"],
                        "normalized": s["normalized"], "kept": s["record_count"],
                        "errors": lvl.get((s["id"], "error"), 0), "warnings": lvl.get((s["id"], "warning"), 0)}
                       for s in src_rows],
        "issue_counts": {f"{k[0]}:{k[1]}": v for k, v in sorted(codes.items())},
        "fetch_errors": fetch_errors,
        "possible_duplicates": len(dups),
        "per_program": dict(Counter(p["program_id"] for r in kept for p in r["programs"]).most_common()),
        "per_tag": dict(Counter(t for r in kept for t in r["service_tags"]).most_common()),
        "field_coverage": {f: sum(1 for r in kept if r.get(f)) for f in
                           ("lat", "languages", "hours", "modality", "fit_tags", "access_mode", "cost", "id_required",
                            "transit_access", "waitlist_status", "accepts_apple_health", "community_feedback")},
        "audit_overrides": audit_report,
        "evidence": {**{k: v for k, v in ev_report.items() if k != "rejected"}, "rejected": ev_report["rejected"][:100],
                     "rejected_count": len(ev_report["rejected"]),
                     "coverage_before": cov_before, "coverage_after": cov_after},
        "burden_score_mean": round(sum(r["burden_score"] for r in kept) / max(len(kept), 1), 1),
        "badges": dict(Counter(b for r in kept for b in r["access_badges"]).most_common()),
        "referrals": {"rows": len(refs), "problems": ref_problems},
        "counties_covered": len({r["county"] for r in kept if r["county"]}),
        "errors": [i for i in issues if i["level"] == "error"][:200],
    }
    (a.out_dir / "build_report.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if not a.no_sources_md and not only:
        write_sources_md(HERE / "SOURCES.md", src_rows)

    print(f"\n{'source':30} {'status':16} {'normalized':>10} {'kept':>6} {'errors':>6} {'warn':>6}")
    for s in report["per_source"]:
        print(f"{s['id']:30} {s['build_status'][:16]:16} {s['normalized']:>10} {s['kept']:>6} {s['errors']:>6} {s['warnings']:>6}")
    print(f"\ntotal kept: {len(kept)}   possible duplicate pairs: {len(dups)}   out: {a.out_dir}")
    if a.strict and (report["errors"] or fetch_errors):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
