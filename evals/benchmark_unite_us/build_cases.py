#!/usr/bin/env python3
"""Turn the synthetic appointment transcripts into intake rows, then run our tool on them.

    python3 evals/benchmark_unite_us/build_cases.py

1. Checks every extraction quote is an exact substring of its transcript (fails loudly if not).
2. Writes transcripts/AMB-XX.md and extractions.json (value, quote, confirm flag per field).
3. Writes cases_intake.csv in the survey v3 persona format (PR 6).
4. Runs engine_v3 (PR 6) and recommend.py (PR 10) to get our top 3 per case: ours_top3.json.
Deterministic, no network, no LLM. Synthetic cases only.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "evals" / "persona_experiment" / "v3"))
from cases_src import CASES  # noqa: E402
import engine_v3 as E  # noqa: E402

HEADER = ("persona_id,synthetic,pregnancy_status,due_date,birth_date,pregnancy_end_date,expected_babies,age,"
          "minor_lives_with_parents,first_pregnancy,adults_in_household,children_ages,state,county,zip,"
          "immigration_status,employment,hours_per_week,weeks_worked_last_12mo,hours_worked_last_12mo,"
          "pfml_self_employed_opt_in,income_earned_monthly,income_other_monthly,income_confidence,insurance,"
          "infant_insurance,current_benefits,breastfeeding,risk_factors,housing_status,hvs_worried_food,"
          "hvs_food_ran_out,transport_barrier,child_special_health_needs,help_wanted,language,transport,religion,"
          "lgbtq_affirming,diet,safety").split(",")
DEFAULTS = dict(synthetic="TRUE", state="WA", religion="no_preference", lgbtq_affirming="no_preference",
                diet="none", safety="no_preference", income_confidence="estimate")
SHORT = {"apple_health_pregnancy": "AH", "apple_health_kids": "AHK", "wic": "WIC", "basic_food": "BF",
         "paid_family_leave": "PFML", "first_steps": "FS", "pregnant_women_assistance": "PWA", "tanf": "TANF",
         "lifeline": "LIFELINE", "liheap": "LIHEAP", "early_head_start": "EHS", "nurse_family_partnership": "NFP",
         "perinatal_support_wa": "PSW", "diaper_program": "DIAPER", "working_connections_child_care": "WCCC",
         "apple_health_rides": "NEMT", "housing_coordinated_entry": "HOUSING", "cyshcn": "CYSHCN", "family_planning_only": "FPO"}


def main():
    bad = []
    (HERE / "transcripts").mkdir(exist_ok=True)
    extractions, rows = [], []
    for c in CASES:
        t = c["transcript"]
        for f, (v, q, conf) in c["fields"].items():
            if q is not None and q not in t:
                bad.append(f"{c['id']}.{f}: {q!r}")
        (HERE / "transcripts" / f"{c['id']}.md").write_text(
            f"# {c['id']}: {c['place']}\n\n**SYNTHETIC. Fictional appointment written for evaluation. "
            f"Not a real patient, clinician or recording.**\n\n```\n{t}```\n")
        extractions.append({
            "case_id": c["id"], "place": c["place"], "synthetic": True,
            "fields": {f: {"value": v, "quote": q, "source": "transcript" if q else "chart_or_not_discussed",
                           "confirm_with_clinician": bool(conf or q is None)}
                       for f, (v, q, conf) in c["fields"].items()},
            "not_in_survey_v3": c["extra"]})
        row = {k: "" for k in HEADER}
        row.update(DEFAULTS)
        row["persona_id"] = "SYN-" + c["id"]
        for f, (v, q, conf) in c["fields"].items():
            row[f] = v
        if row["employment"] == "not_working" and not row["hours_worked_last_12mo"]:
            row["hours_worked_last_12mo"] = "0"
        rows.append(row)
    if bad:
        sys.exit("Quotes not found verbatim in transcript:\n  " + "\n  ".join(bad))
    (HERE / "extractions.json").write_text(json.dumps(extractions, indent=1) + "\n")

    # engine_v3 results, in the column format recommend.py reads
    wide = []
    for p in rows:
        out = dict(p)
        for r in E.evaluate(p):
            k = SHORT[r["program"]]
            out[f"{k}_status"], out[f"{k}_starts"], out[f"{k}_missing"] = r["status"], r["starts"], r["missing_fields"]
            out[f"{k}_sources"], out[f"{k}_note"] = r["source_ids"], r["note"]
        wide.append(out)
    with (HERE / "cases_intake.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(wide[0]))
        w.writeheader()
        w.writerows(wide)
    tmp = HERE / "_ours"
    subprocess.run([sys.executable, str(ROOT / "data" / "services" / "recommend.py"), "--personas",
                    str(HERE / "cases_intake.csv"), "--out-dir", str(tmp), "--examples", "SYN-AMB-01"],
                   check=True, stdout=subprocess.DEVNULL)
    recs = json.loads((tmp / "site_recs.json").read_text())
    (HERE / "ours_top3.json").write_text(json.dumps(recs, indent=1) + "\n")
    n = sum(len(c["fields"]) for c in CASES)
    q = sum(1 for c in CASES for v in c["fields"].values() if v[1])
    cf = sum(1 for e in extractions for v in e["fields"].values() if v["confirm_with_clinician"])
    print(f"{len(CASES)} cases, {n} extracted fields, {q} with a verbatim quote, {cf} flagged for clinician confirmation")


if __name__ == "__main__":
    main()
