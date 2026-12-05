#!/usr/bin/env python3
"""Run the 100 synthetic edge-case profiles through engine_v3 and recommend.py, then check the top 3.

    python3 evals/site_recs/edge_cases/run.py

Writes intake.csv (survey v3 rows + engine results), recs.json, and RESULTS.md (pass / fail / known gap per
profile). Exits 1 if any check fails. Deterministic, no network, no LLM. Synthetic profiles only.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "evals" / "persona_experiment" / "v3"))
sys.path.insert(0, str(ROOT / "data" / "services"))
from personas_src import P  # noqa: E402
import engine_v3 as E  # noqa: E402
import recommend as rc  # noqa: E402

HEADER = ("persona_id,synthetic,pregnancy_status,due_date,birth_date,pregnancy_end_date,expected_babies,age,"
          "minor_lives_with_parents,first_pregnancy,adults_in_household,children_ages,state,county,zip,"
          "immigration_status,employment,hours_per_week,weeks_worked_last_12mo,hours_worked_last_12mo,"
          "pfml_self_employed_opt_in,income_earned_monthly,income_other_monthly,income_confidence,insurance,"
          "infant_insurance,current_benefits,breastfeeding,risk_factors,housing_status,hvs_worried_food,"
          "hvs_food_ran_out,transport_barrier,child_special_health_needs,help_wanted,language,transport,religion,"
          "lgbtq_affirming,diet,safety,veteran,community,disability,contact_preference").split(",")
DEFAULTS = dict(synthetic="TRUE", state="WA", religion="no_preference", lgbtq_affirming="no_preference", diet="none",
                safety="no_preference", income_confidence="estimate", immigration_status="us_citizen",
                language="English", adults_in_household="1", hvs_worried_food="never", hvs_food_ran_out="never",
                transport_barrier="no", child_special_health_needs="no")
SHORT = {"apple_health_pregnancy": "AH", "apple_health_kids": "AHK", "wic": "WIC", "basic_food": "BF",
         "paid_family_leave": "PFML", "first_steps": "FS", "pregnant_women_assistance": "PWA", "tanf": "TANF",
         "lifeline": "LIFELINE", "liheap": "LIHEAP", "early_head_start": "EHS", "nurse_family_partnership": "NFP",
         "perinatal_support_wa": "PSW", "diaper_program": "DIAPER", "working_connections_child_care": "WCCC",
         "apple_health_rides": "NEMT", "housing_coordinated_entry": "HOUSING", "cyshcn": "CYSHCN", "family_planning_only": "FPO"}
NEVER_TAGS = {"migrant_seasonal_head_start", "aian_head_start"}


def build_rows():
    rows = []
    for c in P:
        row = {h: "" for h in HEADER}
        row.update(DEFAULTS)
        row.update(c["row"])
        row["persona_id"] = "SYN-" + c["id"]
        if row["employment"] == "not_working" and not row["hours_worked_last_12mo"]:
            row["hours_worked_last_12mo"] = "0"
        for r in E.evaluate(row):
            k = SHORT[r["program"]]
            row[f"{k}_status"], row[f"{k}_starts"], row[f"{k}_missing"] = r["status"], r["starts"], r["missing_fields"]
            row[f"{k}_sources"], row[f"{k}_note"] = r["source_ids"], r["note"]
        rows.append(row)
    return rows


def general_problems(p, rec, by_id):
    """Rules every pick must keep, whatever the profile."""
    out = []
    risks = set(rc.lst(p.get("risk_factors")))
    for t in rec["top"]:
        s = by_id[t["service_id"]]
        tags = set(s["service_tags"])
        name = t["name"]
        if tags & NEVER_TAGS:
            out.append(f"{name}: tribal or migrant Head Start is never recommended")
        if tags & rc.SENSITIVE_TAGS and "intimate_partner_violence" not in risks and "safety" not in rec["needs_asked"]:
            out.append(f"{name}: survivor service offered without a safety need")
        if tags & rc.SUD_TAGS and "substance_use" not in risks:
            out.append(f"{name}: treatment offered without substance use")
        lim = rc.stated_restrictions(s)
        if lim.get("school_based"):
            out.append(f"{name}: school-based clinic")
        if lim.get("veterans") and p.get("veteran") != "yes":
            out.append(f"{name}: veterans only")
        if lim.get("homeless_only") and p.get("housing_status") not in rc.HOMELESS | {"at_risk"}:
            out.append(f"{name}: for families facing homelessness")
        sdis = rc.site_disabilities(s.get("attributes"))
        if sdis and "any" not in sdis and not sdis & (rc.person_disabilities(p) | ({"mental_health"} if "perinatal_mental_health" in risks else set())) \
                and not ((s.get("attributes") or {}).get("serves_families") and p.get("child_special_health_needs") == "yes") \
                and not set(s.get("languages") or []) & rc.LANG_ALIASES.get(p.get("language") or "", set()):  # signing staff
            out.append(f"{name}: for people with a disability the person did not name")
        if "any" in sdis and (s.get("attributes") or {}).get("disability_only") and not rc.person_disabilities(p):
            out.append(f"{name}: run for disabled people, but the person named no disability")
        if (t["distance_km"] is not None and t["distance_precision"] == "exact"
                and t["distance_km"] > rec["travel_limit_km"]):
            out.append(f"{name}: {t['distance_km']} km is past the {rec['travel_limit_km']} km travel limit")
    return out


def check(c, p, rec, by_id):
    x = c["expect"]
    known = set(x.get("known_gap", []))
    fails, gaps, warns = general_problems(p, rec, by_id), [], []
    met = {n for t in rec["top"] for n in t["needs_met"]}
    direct = {n for t in rec["top"] for n in t["needs_met_directly"]}
    sites = [by_id[t["service_id"]] for t in rec["top"]]

    def miss(key, msg):
        (gaps if key in known else fails).append(msg + (" (known data gap)" if key in known else ""))

    for n in x.get("cover", []):
        if n not in met:
            miss(f"cover:{n}", f"{n} not met by any pick")
    for n in x.get("direct", []):
        if n not in direct:
            miss(f"direct:{n}", f"{n} not met directly by any pick")
    for s in sites:
        bad = set(s["service_tags"]) & set(x.get("forbid_tags", []))
        if bad:
            fails.append(f"{s['name']}: has {', '.join(sorted(bad))}")
        progs = {g["program_id"] for g in s["programs"] if g["relation"] == "delivers"}
        if progs & set(x.get("forbid_prog", [])):
            fails.append(f"{s['name']}: delivers {', '.join(sorted(progs & set(x['forbid_prog'])))}")
    if x.get("any_tag") and not any(set(s["service_tags"]) & set(x["any_tag"]) for s in sites):
        miss("any_tag", "no pick tagged " + " or ".join(x["any_tag"]))
    for f in x.get("any_fit", []):
        if not any(f in (s.get("fit_tags") or []) for s in sites):
            miss(f"any_fit:{f}", f"no pick marked {f.replace('_', ' ')}")
    for lang in x.get("speaks", []):
        if not any(set(s.get("languages") or []) & rc.LANG_ALIASES.get(lang, {lang}) for s in sites):
            miss(f"speaks:{lang}", f"no pick lists {lang}")
    want = rc.person_communities(p)
    for k in x.get("community", []):
        if not any(rc.site_communities(s) & want for s in sites):
            miss(f"community:{k}", f"no pick run for the {k.replace('_', ' ')} community")
    mine = rc.person_disabilities(p)
    for k in x.get("dis_match", []):
        if not any(rc.site_disabilities(s.get("attributes")) & {k} for s in sites):
            miss(f"dis_match:{k}", f"no pick for people who are {k.replace('_', ' ')}")
    if not mine:
        for t in rec["top"]:
            if "your disability" in t["why"] or "any disability" in t["why"]:
                fails.append(f"{t['name']}: disability bonus without a disability answer")
    if not rc.person_communities(p):  # no answer: the preference must not show up
        for t in rec["top"]:
            if "run for your community" in t["why"]:
                fails.append(f"{t['name']}: community bonus without a community answer")
    # Warnings: worth a look, not failures.
    for s in sites:
        if want and rc.site_communities(s) and not rc.site_communities(s) & want:
            warns.append(f"{s['name']}: run for another community ({'; '.join(s['culturally_specific_for'])})")
    names = [s["org"] or s["name"] for s in sites]
    for n in sorted({n for n in names if names.count(n) > 1}):
        warns.append(f"same organization twice: {n}")
    for n in sorted(set(rec["needs_asked"]) & met - direct):
        warns.append(f"{n} met only by a hotline or navigator")
    return fails, gaps, warns


def main():
    services = json.loads((ROOT / "data" / "services" / "out" / "services.json").read_text())
    by_id = {s["id"]: s for s in services}
    places = rc.Places(services, frozen=True)
    rows = build_rows()
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with (HERE / "intake.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    recs, lines, n_fail, n_gap, n_warn = [], [], 0, 0, 0
    for c, p in zip(P, rows):
        rec = rc.recommend(p, services, places)
        fails, gaps, warns = check(c, p, rec, by_id)
        rec["checks"] = {"fail": fails, "known_gap": gaps, "warn": warns}
        n_warn += bool(warns)
        recs.append(rec)
        n_fail += bool(fails)
        n_gap += bool(gaps)
        status = "FAIL" if fails else "gap" if gaps else "pass, warn" if warns else "pass"
        picks = "; ".join(f"{t['name']} ({', '.join(t['needs_met'])}"
                          + (f", {t['distance_km']} km" if t["distance_km"] is not None else "") + ")" for t in rec["top"])
        lines.append(f"| {c['id']} | {p['county']} | {c['why']} | **{status}** | {picks or 'none'} | "
                     + "; ".join(fails + gaps + ["warn: " + w for w in warns]).replace("|", "/") + " |")
    (HERE / "recs.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False) + "\n")
    counties = sorted({p["county"] for p in rows})
    md = ["# Edge-case profiles: site recommendation checks", "",
          f"Generated by `run.py`. {len(P)} synthetic profiles (fictional people) across "
          f"{len(counties)} counties. Checks are in `personas_src.py` (per profile) and `run.py` (general rules).", "",
          f"**{len(P) - n_fail} of {len(P)} pass; {n_fail} fail; {n_gap} show a known data gap; {n_warn} have a warning.**", "",
          "A known data gap is a check we expect to miss until a source is found (the county has no such site).",
          "Warnings (same organization twice, an asked need met only by a hotline) are worth a look but not failures.", "",
          "| Profile | County | Case | Result | Top 3 (needs met, distance) | Problems |", "|---|---|---|---|---|---|"]
    (HERE / "RESULTS.md").write_text("\n".join(md + lines) + "\n")
    print(f"{len(P)} profiles, {len(P) - n_fail} pass, {n_fail} fail, {n_gap} known gaps, {n_warn} warnings")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
