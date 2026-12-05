"""Summaries quoted in FINDINGS.md. Run after run_experiment.py."""
import collections as C
import csv
from pathlib import Path

R = Path(__file__).resolve().parent / "results"
S = ["AH", "WIC", "BF", "PFML", "FS"]
rows = list(csv.DictReader((R / "synthetic_wa_personas_100_with_eligibility.csv").open()))


def group(x):
    if x["pregnancy_status"] == "not_pregnant":
        return "not pregnant (no pregnancy-end date or children's ages collected)"
    if x["AH_status"] == "missing_info":
        return "blocked by missing info"
    if "period ended" in x["AH_note"]:
        return "postpartum past the 12-month windows"
    pct = x["_income_pct_fpl"]
    if pct and int(pct) <= 300:
        return "income 215-300% FPL"
    return "income over 300% FPL"


out = []
p = out.append
p(f"pregnancy_status: {dict(C.Counter(x['pregnancy_status'] for x in rows))}")
p(f"ages <20: {sum(int(x['age']) < 20 for x in rows)}, minors <18: {sum(int(x['age']) < 18 for x in rows)}")
p(f"strata: {dict(C.Counter(x['_stratum'] for x in rows))}")
p(f"programs eligible now per persona: {dict(sorted(C.Counter(int(x['n_now']) for x in rows).items()))}")
p(f"personas with >=1 eligible_later: {sum(int(x['n_later']) > 0 for x in rows)}; only-later (0 now): "
  f"{sum(x['n_now'] == '0' and int(x['n_later']) > 0 for x in rows)}")
p(f"personas with >=1 missing_info: {sum(int(x['n_missing']) > 0 for x in rows)}; with >=1 needs_review: "
  f"{sum(int(x['n_review']) > 0 for x in rows)}")
p("personas with each missing field: " + str(dict(C.Counter(
    f for x in rows for f in set(";".join(x[s + "_missing"] for s in S).split(";")) if f).most_common())))
p(f"Apple Health eligible now but not enrolled: {sum(x['AH_status'] == 'eligible_now' and 'Already' not in x['AH_note'] for x in rows)} "
  f"(uninsured {sum(x['AH_status'] == 'eligible_now' and 'Already' not in x['AH_note'] and x['insurance'] == 'none' for x in rows)}, "
  f"private {sum(x['AH_status'] == 'eligible_now' and 'Already' not in x['AH_note'] and x['insurance'] == 'private' for x in rows)})")
p(f"personas where WIC or First Steps waits on Apple Health enrollment: "
  f"{sum('after Apple Health' in x['WIC_starts'] + x['FS_starts'] for x in rows)}")
z = [x for x in rows if x["n_now"] == "0"]
p(f"zero eligible_now: {len(z)} -> {dict(C.Counter(group(x) for x in z))}")
n = [x for x in z if x["n_later"] == "0"]
p(f"zero now AND zero later: {len(n)} -> {dict(C.Counter(group(x) for x in n))}")
p(f"postpartum past 12 months: {sum('period ended' in x['AH_note'] for x in rows)} of "
  f"{sum(x['pregnancy_status'] == 'postpartum' for x in rows)} postpartum")
p("pregnant & PFML not_eligible by employment: " + str(dict(C.Counter(
    x["employment"] for x in rows if x["PFML_status"] == "not_eligible" and x["pregnancy_status"] == "pregnant"))))
p(f"first-time pregnant (home-visiting candidates, unscored): "
  f"{sum(x['pregnancy_status'] == 'pregnant' and x['first_pregnancy'] == 'TRUE' for x in rows)}")
p("enrolled but rules disagree: " + str([(x["persona_id"], s) for x in rows for s in S if "Our rules alone" in x[s + "_note"]]))
p("needs_review: " + str(dict(C.Counter(s for x in rows for s in S if x[s + "_status"] == "needs_review"))))
p("undocumented: " + str([(x["persona_id"], x["pregnancy_status"], *[x[s + "_status"] for s in S])
                           for x in rows if x["immigration_status"] == "undocumented"]))
(R / "analysis.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
