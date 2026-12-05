"""Run 2: evaluate the 100 new synthetic personas with engine_v2 and write results + stats.

python3 evals/persona_experiment/v2/run_v2.py
"""
import collections as C
import csv
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine_v2 as E  # noqa: E402

PERSONAS = HERE.parents[1] / "personas" / "synthetic_wa_personas_run2_100.csv"
RUN1 = HERE.parent / "results" / "synthetic_wa_personas_100_with_eligibility.csv"
OUT = HERE / "results"
CORE5 = ["apple_health_pregnancy", "wic", "basic_food", "paid_family_leave", "first_steps"]
SHORT = {"apple_health_pregnancy": "AH", "apple_health_kids": "AHK", "wic": "WIC", "basic_food": "BF",
         "paid_family_leave": "PFML", "first_steps": "FS", "pregnant_women_assistance": "PWA", "tanf": "TANF",
         "lifeline": "LIFELINE", "liheap": "LIHEAP", "early_head_start": "EHS", "nurse_family_partnership": "NFP",
         "perinatal_support_wa": "PSW", "diaper_program": "DIAPER"}
GOOD = {"eligible_now", "eligible_later", "likely_fit"}


def main():
    people = list(csv.DictReader(PERSONAS.open()))
    OUT.mkdir(exist_ok=True)
    long_rows, wide, s = [], [], {}
    for p in people:
        res = E.evaluate(p)
        asked, skipped = E.plan_questions(p)
        asked_oracle, _ = E.plan_questions(p, oracle=True)
        plan = E.action_plan(p, res)
        for r in res:
            long_rows.append({"persona_id": p["persona_id"], "synthetic": "TRUE", **r,
                              "source_urls": ";".join(E.SRC[x] for x in r["source_ids"].split(";") if x)})
        row = dict(p)
        for r in res:
            k = SHORT[r["program"]]
            row[f"{k}_status"], row[f"{k}_starts"], row[f"{k}_missing"] = r["status"], r["starts"], r["missing_fields"]
            row[f"{k}_sources"], row[f"{k}_note"] = r["source_ids"], r["note"]
        cnt = C.Counter(r["status"] for r in res)
        for st in ("eligible_now", "eligible_later", "likely_fit", "needs_review", "missing_info", "not_eligible"):
            row[f"n_{st}"] = cnt.get(st, 0)
        row["n_core5_now_or_later"] = sum(r["status"] in ("eligible_now", "eligible_later") for r in res if r["program"] in CORE5)
        row["borderline_programs"] = ";".join(SHORT[r["program"]] for r in res if "borderline_income" in r["flags"])
        row["questions_asked"] = len(asked)
        row["questions_asked_if_all_known"] = len(asked_oracle)
        row["questions_skipped"] = ";".join(skipped)
        row["action_plan"] = " | ".join(plan)
        wide.append(row)

    with (OUT / "run2_results_long.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(long_rows[0]))
        w.writeheader()
        w.writerows(long_rows)
    with (OUT / "synthetic_wa_personas_run2_100_with_eligibility.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(wide[0]))
        w.writeheader()
        w.writerows(wide)
    # determinism
    again = [r["status"] for p in people for r in E.evaluate(p)]
    assert again == [r["status"] for r in long_rows]
    s["results_sha256_16"] = hashlib.sha256(json.dumps(long_rows, sort_keys=True).encode()).hexdigest()[:16]

    s["mix"] = {k: dict(C.Counter(p[k] for p in people)) for k in ("pregnancy_status", "immigration_status", "employment", "_stratum")}
    s["counts"] = {SHORT[k]: dict(C.Counter(r["status"] for r in long_rows if r["program"] == k)) for k in E.PROGRAMS}
    s["per_persona_good"] = dict(sorted(C.Counter(sum(r[f"{v}_status"] in GOOD for v in SHORT.values()) for r in wide).items()))
    s["zero_good"] = [r["persona_id"] for r in wide if not any(r[f"{v}_status"] in GOOD for v in SHORT.values())]
    s["core5_zero_but_expanded_some"] = [r["persona_id"] for r in wide if r["n_core5_now_or_later"] == 0 and
                                         any(r[f"{SHORT[k]}_status"] in GOOD for k in E.PROGRAMS if k not in CORE5)]
    s["core5_zero_expanded_only_universal"] = [r["persona_id"] for r in wide if r["n_core5_now_or_later"] == 0 and not any(
        r[f"{SHORT[k]}_status"] in GOOD for k in E.PROGRAMS if k not in CORE5 and k != "perinatal_support_wa")]
    s["core5_zero_now_or_later"] = sum(r["n_core5_now_or_later"] == 0 for r in wide)
    s["personas_any"] = {st: sum(r[f"n_{st}"] > 0 for r in wide) for st in
                         ("eligible_now", "eligible_later", "likely_fit", "needs_review", "missing_info")}
    s["missing_fields_personas"] = dict(C.Counter(f for r in wide for f in set(
        x for v in SHORT.values() for x in r[f"{v}_missing"].split(";") if x)).most_common())
    s["flags"] = dict(C.Counter(f for r in long_rows for f in r["flags"].split(";") if f).most_common())
    s["borderline_personas"] = sum(bool(r["borderline_programs"]) for r in wide)
    s["chain_personas"] = sum(any("after Apple Health" in r[f"{v}_starts"] for v in SHORT.values()) for r in wide)
    total_q = len(E.QUESTION_ORDER) + len(E.FIT_PREFS)
    qa = [r["questions_asked"] for r in wide]
    qo = [r["questions_asked_if_all_known"] for r in wide]
    s["questions"] = {"total_possible": total_q, "eligibility_questions": len(E.QUESTION_ORDER),
                      "mean_asked": round(sum(qa) / len(qa), 1), "mean_asked_oracle": round(sum(qo) / len(qo), 1), "min": min(qa), "max": max(qa),
                      "skip_rate_by_field": dict(C.Counter(f for r in wide for f in r["questions_skipped"].split(";") if f).most_common())}
    # fit prefs never matter
    rng = random.Random(1)
    s["fit_pref_violations"] = sum(E.statuses(p) != E.statuses({**p, **{f: rng.choice(["x", "", "required"]) for f in E.FIT_PREFS}})
                                   for p in people)
    # blank-one-field ablation (500 -> 1400 decisions)
    abl = {}
    for f, _, _ in E.QUESTION_ORDER:
        abl[f] = sum(sum(a != b for a, b in zip(E.statuses(p), E.statuses({**p, f: ""}))) for p in people)
    s["blank_field_decision_changes"] = dict(sorted(abl.items(), key=lambda x: -x[1]))
    # +/- $100 cliffs
    cl = 0
    for p in people:
        if p["income_earned_monthly"] in ("",):
            continue
        for dlt in (100, -100):
            q = {**p, "income_earned_monthly": str(max(0, int(p["income_earned_monthly"]) + dlt))}
            cl += E.statuses(p) != E.statuses(q)
    s["cliff_100_persona_moves"] = cl
    # run 1 vs run 2 on the five shared programs (different personas; compare shares)
    r1 = list(csv.DictReader(RUN1.open()))
    m1 = {"AH": "AH", "WIC": "WIC", "BF": "BF", "PFML": "PFML", "FS": "FS"}
    s["run1_vs_run2_core5"] = {k: {"run1": dict(C.Counter(x[f"{k}_status"] for x in r1)),
                                   "run2": dict(C.Counter(x[f"{k}_status"] for x in wide))} for k in m1}
    s["run1_missing_personas"] = sum(any(x[f"{k}_missing"] for k in m1) for x in r1)
    s["run2_core5_missing_personas"] = sum(any(x[f"{k}_missing"] for k in m1) for x in wide)
    (OUT / "stats_run2.json").write_text(json.dumps(s, indent=1, default=str))
    print(json.dumps(s, indent=1, default=str))


if __name__ == "__main__":
    main()
