"""Run 3: evaluate 100 new synthetic personas with engine_v3 (needs layer, follow-ups, top-3 plan).

python3 evals/persona_experiment/v3/run_v3.py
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
import engine_v3 as E  # noqa: E402

PERSONAS = HERE.parents[1] / "personas" / "synthetic_wa_personas_run3_100.csv"
RUN2 = HERE.parent / "v2" / "results" / "synthetic_wa_personas_run2_100_with_eligibility.csv"
OUT = HERE / "results"
SHORT = {"apple_health_pregnancy": "AH", "apple_health_kids": "AHK", "wic": "WIC", "basic_food": "BF",
         "paid_family_leave": "PFML", "first_steps": "FS", "pregnant_women_assistance": "PWA", "tanf": "TANF",
         "lifeline": "LIFELINE", "liheap": "LIHEAP", "early_head_start": "EHS", "nurse_family_partnership": "NFP",
         "perinatal_support_wa": "PSW", "diaper_program": "DIAPER", "working_connections_child_care": "WCCC",
         "apple_health_rides": "NEMT", "housing_coordinated_entry": "HOUSING", "cyshcn": "CYSHCN"}
STATUSES = ("eligible_now", "eligible_later", "likely_fit", "needs_review", "missing_info", "declined", "not_eligible")
NEW3 = ["working_connections_child_care", "apple_health_rides", "housing_coordinated_entry", "cyshcn"]


def main():
    people = list(csv.DictReader(PERSONAS.open()))
    OUT.mkdir(exist_ok=True)
    long_rows, wide, s = [], [], {}
    for p in people:
        res = E.evaluate(p)
        top, rest = E.plan_v3(p, res)
        fu = E.follow_ups(p, res, top)
        asked, skipped = E.plan_questions(p)
        asked_n, screened_n = E.needs(p)
        for r in res:
            long_rows.append({"persona_id": p["persona_id"], "synthetic": "TRUE", **r,
                              "source_urls": ";".join(E.SRC[x] for x in r["source_ids"].split(";") if x)})
        row = dict(p)
        for r in res:
            k = SHORT[r["program"]]
            row[f"{k}_status"], row[f"{k}_starts"], row[f"{k}_missing"] = r["status"], r["starts"], r["missing_fields"]
            row[f"{k}_sources"], row[f"{k}_note"] = r["source_ids"], r["note"]
        cnt = C.Counter(r["status"] for r in res)
        for st in STATUSES:
            row[f"n_{st}"] = cnt.get(st, 0)
        row["needs_asked"] = ";".join(sorted(asked_n))
        row["needs_screened"] = ";".join(sorted(screened_n))
        row["top3"] = " | ".join(f"{t['label']} [{t['status']}{'; waitlist likely' if t['waitlist'] else ''}]" +
                                 (f" - {t['why']}" if t["why"] else "") for t in top)
        row["also_available"] = " | ".join(t["label"] for t in rest)
        row["n_actionable"] = len(top) + len(rest)
        row["top3_matches_need"] = sum(bool(t["why"]) for t in top)
        row["follow_ups"] = " | ".join(fu)
        row["n_follow_ups"] = len(fu)
        row["client_text"] = E.client_text(p, top)
        row["questions_asked"] = len(asked)
        row["questions_skipped"] = ";".join(skipped)
        wide.append(row)
    for name, rows in (("run3_results_long.csv", long_rows), ("synthetic_wa_personas_run3_100_with_eligibility.csv", wide)):
        with (OUT / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    assert [r["status"] for p in people for r in E.evaluate(p)] == [r["status"] for r in long_rows]
    s["results_sha256_16"] = hashlib.sha256(json.dumps(long_rows, sort_keys=True).encode()).hexdigest()[:16]
    s["mix"] = {k: dict(C.Counter(p[k] for p in people)) for k in ("pregnancy_status", "housing_status", "_stratum", "employment")}
    s["counts"] = {SHORT[k]: dict(C.Counter(r["status"] for r in long_rows if r["program"] == k)) for k in E.PROGRAMS}
    s["actionable_per_persona"] = {"mean": round(sum(r["n_actionable"] for r in wide) / 100, 1),
                                   "max": max(r["n_actionable"] for r in wide),
                                   "hist": dict(sorted(C.Counter(r["n_actionable"] for r in wide).items()))}
    with_need = [r for r in wide if r["needs_asked"] or r["needs_screened"]]
    s["needs"] = {"personas_with_any_need": len(with_need),
                  "asked_freq": dict(C.Counter(n for r in wide for n in r["needs_asked"].split(";") if n).most_common()),
                  "screened_only_freq": dict(C.Counter(n for r in wide for n in r["needs_screened"].split(";") if n).most_common()),
                  "help_wanted_declined": sum(p["help_wanted"] == "declined" for p in people),
                  "hvs_positive": sum(p["hvs_worried_food"] in ("often", "sometimes") or p["hvs_food_ran_out"] in ("often", "sometimes") for p in people),
                  "top3_with_need_match_mean": round(sum(r["top3_matches_need"] for r in with_need) / max(1, len(with_need)), 2)}
    # needs with no matching program actionable
    unmet = C.Counter()
    for p, r in zip(people, wide):
        a, sc = E.needs(p)
        res = {x["program"]: x for x in E.evaluate(p)}
        for n in a | sc:
            if not any(res[pr]["status"] in E.GOOD for pr in E.NEED_PROGRAMS[n]):
                unmet[n] += 1
    s["needs_without_any_program"] = dict(unmet.most_common())
    s["follow_ups"] = {"mean": round(sum(r["n_follow_ups"] for r in wide) / 100, 1), "max": max(r["n_follow_ups"] for r in wide),
                       "kinds": dict(C.Counter(x.split(": ", 1)[1].split(" (")[0][:60] for r in wide for x in r["follow_ups"].split(" | ") if x).most_common(12))}
    s["declined"] = {"decisions": sum(r["status"] == "declined" for r in long_rows),
                     "personas": sum(r["n_declined"] > 0 for r in wide)}
    s["missing_personas"] = sum(r["n_missing_info"] > 0 for r in wide)
    s["missing_fields"] = dict(C.Counter(f for r in long_rows for f in r["missing_fields"].split(";") if f).most_common())
    s["questions"] = {"eligibility_and_needs_questions": len(E.QUESTION_ORDER), "mean_asked": round(sum(r["questions_asked"] for r in wide) / 100, 1),
                      "min": min(r["questions_asked"] for r in wide), "max": max(r["questions_asked"] for r in wide)}
    s["doubled_up"] = {"personas": sum(p["housing_status"] == "doubled_up" for p in people),
                       "ehs_via_homeless_any_category": sum("homeless_incl_doubled_up" in r["flags"] for r in long_rows),
                       "ehs_via_homeless_doubled_up_only": sum("homeless_incl_doubled_up" in r["flags"] and pp["housing_status"] == "doubled_up"
                                                               for r in long_rows for pp in people if pp["persona_id"] == r["persona_id"])}
    s["new_programs_good"] = {SHORT[k]: sum(r["program"] == k and r["status"] in E.GOOD for r in long_rows) for k in NEW3}
    prof = [r for r in wide if r["_stratum"] == "interview_profile"]
    rnd = [r for r in wide if r["_stratum"] == "random"]
    s["interview_profile_vs_random"] = {
        lab: {"n": len(g), "mean_now": round(sum(r["n_eligible_now"] for r in g) / len(g), 1),
              "mean_likely": round(sum(r["n_likely_fit"] for r in g) / len(g), 1),
              "mean_actionable": round(sum(r["n_actionable"] for r in g) / len(g), 1),
              "mean_follow_ups": round(sum(r["n_follow_ups"] for r in g) / len(g), 1),
              "wccc_good": sum(r["WCCC_status"] in E.GOOD for r in g), "housing_good": sum(r["HOUSING_status"] in E.GOOD for r in g),
              "nemt_good": sum(r["NEMT_status"] in E.GOOD for r in g)}
        for lab, g in (("interview_profile", prof), ("random", rnd))}
    # invariance: needs and fit prefs never change a status
    rng = random.Random(3)
    nv, order_changed = 0, 0
    allneeds = list(E.NEED_PROGRAMS)
    for p in people:
        q = {**p, "help_wanted": ";".join(rng.sample(allneeds, 3)), "hvs_worried_food": rng.choice(["often", "never"]),
             "hvs_food_ran_out": rng.choice(["often", "never"]), "transport_barrier": rng.choice(["yes", "no"])}
        for f in E.FIT_PREFS + ["transport"]:
            q[f] = rng.choice(["x", "", "required"])
        nv += E.statuses(p) != E.statuses(q)
        order_changed += [t["program"] for t in E.plan_v3(p, E.evaluate(p))[0]] != [t["program"] for t in E.plan_v3(q, E.evaluate(q))[0]]
    s["needs_and_prefs_status_violations"] = nv
    s["needs_scramble_changed_top3"] = order_changed
    r2 = list(csv.DictReader(RUN2.open()))
    s["run2_reference"] = {"questions_mean": round(sum(int(r["questions_asked"]) for r in r2) / 100, 1),
                           "actionable_mean": round(sum(int(r["n_eligible_now"]) + int(r["n_eligible_later"]) + int(r["n_likely_fit"]) for r in r2) / 100, 1),
                           "missing_personas": sum(int(r["n_missing_info"]) > 0 for r in r2)}
    (OUT / "stats_run3.json").write_text(json.dumps(s, indent=1, default=str))
    print(json.dumps(s, indent=1, default=str))


if __name__ == "__main__":
    main()
