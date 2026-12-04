"""Run the 100 synthetic personas through the prototype engine and write results + stats.

python3 evals/persona_experiment/run_experiment.py
"""
import collections
import csv
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prototype_engine as eng  # noqa: E402

PERSONAS = HERE.parent / "personas" / "synthetic_wa_personas_100.csv"
OUT = HERE / "results"
PREF_FIELDS = ["language", "transport", "religion", "lgbtq_affirming", "diet", "safety"]
ABLATE_FIELDS = ["pregnancy_status", "due_date", "birth_date", "household_size", "household_income_monthly",
                 "age", "insurance", "immigration_status", "current_benefits", "employment",
                 "hours_worked_last_12mo", "first_pregnancy", "risk_factors", "zip", "county"]
SHORT = {"apple_health_pregnancy": "AH", "wic": "WIC", "basic_food": "BF",
         "paid_family_leave": "PFML", "first_steps": "FS"}


def load():
    with PERSONAS.open() as f:
        return list(csv.DictReader(f))


def statuses(p, sc="baseline"):
    return {r["program"]: r["status"] for r in eng.evaluate(p, sc)}


def main():
    people = load()
    OUT.mkdir(exist_ok=True)
    stats = {}

    # ---- baseline, long format -----------------------------------------------------
    long_rows = []
    for p in people:
        for r in eng.evaluate(p):
            long_rows.append({"persona_id": p["persona_id"], "synthetic": "TRUE", **r,
                              "source_urls": ";".join(eng.SRC[s] for s in r["source_ids"].split(";") if s)})
    with (OUT / "baseline_results_long.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(long_rows[0]))
        w.writeheader()
        w.writerows(long_rows)
    digest = hashlib.sha256(json.dumps(long_rows, sort_keys=True).encode()).hexdigest()[:16]
    again = [r for p in people for r in eng.evaluate(p)]
    assert [r["status"] for r in again] == [r["status"] for r in long_rows], "non-deterministic!"
    stats["results_sha256_16"] = digest

    # ---- scenarios -------------------------------------------------------------------
    by_sc = {sc: {p["persona_id"]: statuses(p, sc) for p in people} for sc in eng.SCENARIOS}
    sc_rows, sc_summary = [], {}
    for sc in eng.SCENARIOS:
        cnt = collections.Counter((prog, st) for pid in by_sc[sc] for prog, st in by_sc[sc][pid].items())
        changed = [(pid, prog, by_sc["baseline"][pid][prog], st)
                   for pid in by_sc[sc] for prog, st in by_sc[sc][pid].items() if st != by_sc["baseline"][pid][prog]]
        sc_summary[sc] = {"counts": {f"{SHORT[a]}:{b}": n for (a, b), n in sorted(cnt.items())},
                          "changed_vs_baseline": len(changed),
                          "personas_changed": len({c[0] for c in changed}),
                          "changes": collections.Counter(f"{SHORT[c[1]]}: {c[2]} -> {c[3]}" for c in changed)}
        for c in changed:
            sc_rows.append({"scenario": sc, "persona_id": c[0], "program": c[1], "baseline": c[2], "scenario_status": c[3]})
    with (OUT / "scenario_changes.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["scenario", "persona_id", "program", "baseline", "scenario_status"])
        w.writeheader()
        w.writerows(sc_rows)
    stats["scenarios"] = sc_summary

    # ---- wide CSV for humans -----------------------------------------------------------
    wide = []
    for p in people:
        res = {r["program"]: r for r in eng.evaluate(p)}
        row = dict(p)
        for prog, s in SHORT.items():
            r = res[prog]
            row[f"{s}_status"] = r["status"]
            row[f"{s}_starts"] = r["starts"]
            row[f"{s}_missing"] = r["missing_fields"]
            row[f"{s}_rules"] = r["rule_ids"]
            row[f"{s}_sources"] = r["source_ids"]
            row[f"{s}_note"] = r["note"]
        row["n_now"] = sum(r["status"] == "eligible_now" for r in res.values())
        row["n_later"] = sum(r["status"] == "eligible_later" for r in res.values())
        row["n_missing"] = sum(r["status"] == "missing_info" for r in res.values())
        row["n_review"] = sum(r["status"] == "needs_review" for r in res.values())
        for sc in eng.SCENARIOS:
            if sc == "baseline":
                continue
            diff = [f"{SHORT[k]}:{by_sc['baseline'][p['persona_id']][k]}->{v}"
                    for k, v in by_sc[sc][p["persona_id"]].items() if v != by_sc["baseline"][p["persona_id"]][k]]
            row[f"if_{sc}"] = ";".join(diff)
        wide.append(row)
    with (OUT / "synthetic_wa_personas_100_with_eligibility.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(wide[0]))
        w.writeheader()
        w.writerows(wide)

    # ---- distribution stats -----------------------------------------------------------------
    base = by_sc["baseline"]
    stats["baseline_counts"] = {SHORT[prog]: dict(collections.Counter(base[pid][prog] for pid in base))
                                for prog in eng.PROGRAMS}
    stats["now_count_hist"] = dict(sorted(collections.Counter(r["n_now"] for r in wide).items()))
    stats["personas_with_any_later"] = sum(r["n_later"] > 0 for r in wide)
    stats["personas_with_any_missing"] = sum(r["n_missing"] > 0 for r in wide)
    stats["personas_with_any_review"] = sum(r["n_review"] > 0 for r in wide)
    stats["personas_zero_now_zero_later"] = [r["persona_id"] for r in wide if r["n_now"] == 0 and r["n_later"] == 0]
    stats["missing_fields_freq"] = dict(collections.Counter(
        f for r in long_rows for f in r["missing_fields"].split(";") if f).most_common())
    stats["flags_freq"] = dict(collections.Counter(
        f for r in long_rows for f in r["flags"].split(";") if f).most_common())
    stats["later_reasons"] = dict(collections.Counter(
        f"{SHORT[r['program']]}: {'date' if r['starts'][:2] == '20' else r['starts']}"
        for r in long_rows if r["status"] == "eligible_later"))
    # who falls through: low income (<=215% FPL), pregnant/postpartum, but zero eligible_now
    gaps = []
    for r in wide:
        if r["n_now"] == 0:
            gaps.append({k: r[k] for k in ("persona_id", "pregnancy_status", "birth_date", "household_income_monthly",
                                            "_income_pct_fpl", "immigration_status", "insurance", "employment",
                                            "hours_worked_last_12mo", "_missing")} |
                        {f"{s}": r[f"{s}_status"] for s in SHORT.values()})
    stats["zero_now"] = gaps

    # ---- input importance: blank one field at a time, count changed decisions -------------------
    imp = {}
    for fld in ABLATE_FIELDS:
        n = 0
        for p in people:
            q = dict(p)
            q[fld] = ""
            if fld == "pregnancy_status":
                q[fld] = "not_pregnant"  # unknown status behaves like no pregnancy recorded
            a, b = statuses(p), statuses(q)
            n += sum(a[k] != b[k] for k in a)
        imp[fld] = n
    stats["blank_field_decision_changes"] = dict(sorted(imp.items(), key=lambda x: -x[1]))

    # ---- fit preferences must not matter ----------------------------------------------------------
    rng = random.Random(1)
    pref_changes = 0
    for p in people:
        q = dict(p)
        for fld in PREF_FIELDS:
            q[fld] = rng.choice(["x", "", "required", "Spanish", "none"])
        pref_changes += statuses(p) != statuses(q)
    stats["fit_pref_invariance_violations"] = pref_changes

    # ---- cliffs: +/- $100/month -------------------------------------------------------------------
    cliffs = []
    for p in people:
        if p["household_income_monthly"] == "":
            continue
        for delta in (100, -100):
            q = dict(p)
            q["household_income_monthly"] = str(max(0, int(p["household_income_monthly"]) + delta))
            a, b = statuses(p), statuses(q)
            ch = [f"{SHORT[k]}:{a[k]}->{b[k]}" for k in a if a[k] != b[k]]
            if ch:
                cliffs.append({"persona_id": p["persona_id"], "delta": delta, "changes": ch,
                               "stratum": p["_stratum"]})
    stats["cliff_100"] = cliffs

    # ---- income ladder for one synthetic family (household of 3 incl. unborn, citizen, 40h/wk) ---
    ladder = []
    tmpl = dict(people[0])
    tmpl.update({"pregnancy_status": "pregnant", "due_date": "2027-05-01", "birth_date": "", "household_size": "3",
                 "insurance": "none", "immigration_status": "us_citizen", "current_benefits": "",
                 "employment": "full_time", "hours_per_week": "40", "weeks_worked_last_12mo": "52",
                 "hours_worked_last_12mo": "2080", "age": "27"})
    prev = None
    for inc in range(0, 8001, 10):
        tmpl["household_income_monthly"] = str(inc)
        s = statuses(tmpl)
        key = tuple(sorted((SHORT[k], v) for k, v in s.items()))
        if key != prev:
            ladder.append({"income": inc, "now": [SHORT[k] for k, v in s.items() if v == "eligible_now"],
                           "later": [SHORT[k] for k, v in s.items() if v == "eligible_later"],
                           "review": [SHORT[k] for k, v in s.items() if v == "needs_review"]})
            prev = key
    stats["income_ladder_hh3_pregnant_citizen"] = ladder

    (OUT / "stats.json").write_text(json.dumps(stats, indent=2, default=str))
    print(json.dumps({k: stats[k] for k in ("baseline_counts", "now_count_hist", "personas_with_any_later",
                                             "personas_with_any_missing", "personas_with_any_review",
                                             "missing_fields_freq", "later_reasons",
                                             "blank_field_decision_changes", "fit_pref_invariance_violations",
                                             "income_ladder_hh3_pregnant_citizen", "results_sha256_16")},
                     indent=1, default=str))
    for sc, v in sc_summary.items():
        print(sc, v["changed_vs_baseline"], v["personas_changed"], dict(v["changes"]))


if __name__ == "__main__":
    main()
