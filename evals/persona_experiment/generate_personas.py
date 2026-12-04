"""Generate 100 SYNTHETIC Washington State personas for the eligibility experiment.

Every row is fictional. No real people, no real records. Seeded, so the CSV is
reproducible: `python3 evals/persona_experiment/generate_personas.py`.

Fields follow docs/intake-fields.md. A few helper columns (prefixed `_`) are
derived for analysis only and are not intake fields.
"""
import csv
import datetime as dt
import random
from pathlib import Path

SEED = 20261204
REF_DATE = dt.date(2026, 12, 4)  # "today" for every persona
N = 100
OUT = Path(__file__).resolve().parents[1] / "personas" / "synthetic_wa_personas_100.csv"

# County -> sample of ZIPs in that county (context only; zip does not change eligibility
# for any of the five programs, all of which are statewide).
COUNTY_ZIPS = {
    "King": ["98101", "98118", "98168", "98003", "98030"],
    "Pierce": ["98402", "98405", "98444"],
    "Snohomish": ["98201", "98204"],
    "Spokane": ["99201", "99207"],
    "Clark": ["98660", "98682"],
    "Yakima": ["98901", "98902"],
    "Thurston": ["98501"],
    "Whatcom": ["98225"],
    "Kitsap": ["98337"],
    "Benton": ["99336"],
    "Franklin": ["99301"],
    "Grant": ["98837"],
    "Cowlitz": ["98632"],
    "Skagit": ["98273"],
    "Chelan": ["98801"],
    "Grays Harbor": ["98520"],
    "Clallam": ["98362"],
    "Walla Walla": ["99362"],
    "Okanogan": ["98841"],
    "Whitman": ["99163"],
}
# Rough population weighting (big counties more likely).
COUNTY_WEIGHTS = {"King": 28, "Pierce": 12, "Snohomish": 10, "Spokane": 7, "Clark": 7,
                  "Yakima": 5, "Thurston": 4, "Whatcom": 3, "Kitsap": 3, "Benton": 3,
                  "Franklin": 2, "Grant": 2, "Cowlitz": 2, "Skagit": 2, "Chelan": 1,
                  "Grays Harbor": 1, "Clallam": 1, "Walla Walla": 1, "Okanogan": 1, "Whitman": 1}

IMMIGRATION = [("us_citizen", 66), ("lpr_5yr_plus", 5), ("lpr_under_5yr", 4),
               ("refugee_asylee", 2), ("other_lawfully_present", 3), ("daca", 1),
               ("undocumented", 7), ("prefer_not_to_say", 12)]
LANGS = [("English", 70), ("Spanish", 16), ("Vietnamese", 3), ("Russian", 2), ("Somali", 2),
         ("Chinese", 2), ("Tagalog", 2), ("Ukrainian", 2), ("Marshallese", 1)]
WA_MIN_WAGE_2026 = 17.13  # plausibility floor for hourly pay only, not an eligibility rule


def wpick(rng, pairs):
    items, weights = zip(*pairs)
    return rng.choices(items, weights=weights, k=1)[0]


def monthly_from_hourly(wage, hours):
    return wage * hours * 52 / 12


def make_persona(rng, i):
    p = {"persona_id": f"SYN-WA-{i:03d}", "synthetic": "TRUE"}

    # --- pregnancy status and dates -------------------------------------------------
    status = wpick(rng, [("pregnant", 55), ("postpartum", 35), ("not_pregnant", 10)])
    p["pregnancy_status"] = status
    p["due_date"] = p["birth_date"] = ""
    babies = 2 if rng.random() < 0.03 else 1
    if status == "pregnant":
        weeks = rng.randint(6, 39)
        p["due_date"] = (REF_DATE + dt.timedelta(days=(40 - weeks) * 7)).isoformat()
        p["_weeks_pregnant"] = weeks
    elif status == "postpartum":
        days = rng.randint(3, 540)  # up to ~18 months, so some fall outside 12-month windows
        p["birth_date"] = (REF_DATE - dt.timedelta(days=days)).isoformat()
        p["_weeks_pregnant"] = ""
    else:
        p["_weeks_pregnant"] = ""
    p["_babies"] = babies if status != "not_pregnant" else 0

    # --- age, household -------------------------------------------------------------
    age = int(min(44, max(18, rng.gauss(29, 5.5))))
    if rng.random() < 0.06:
        age = rng.randint(15, 17)  # over-sample minors a little so the edge case appears
    p["age"] = age
    partner = rng.random() < (0.25 if age < 20 else 0.62)
    other_adults = 0
    if age < 20 and rng.random() < 0.6:
        other_adults = rng.randint(1, 2)  # lives with parent(s)
    elif rng.random() < 0.08:
        other_adults = 1  # relative / roommate sharing a household
    first = rng.random() < (0.85 if age < 22 else 0.38)
    kids = 0 if first else rng.choices([1, 2, 3, 4], weights=[50, 30, 13, 7])[0]
    p["first_pregnancy"] = "TRUE" if first else "FALSE"
    hh = 1 + int(partner) + other_adults + kids + p["_babies"]
    p["household_size"] = hh
    p["_has_partner"] = "TRUE" if partner else "FALSE"

    # --- location -------------------------------------------------------------------
    county = wpick(rng, list(COUNTY_WEIGHTS.items()))
    p["state"] = "WA"
    p["county"] = county
    p["zip"] = rng.choice(COUNTY_ZIPS[county])

    # --- immigration ----------------------------------------------------------------
    imm = wpick(rng, IMMIGRATION)
    if age < 18 and imm in ("lpr_5yr_plus",):
        imm = "us_citizen"
    p["immigration_status"] = imm

    # --- employment and hours (applicant) --------------------------------------------
    if age < 18:
        emp = wpick(rng, [("student", 60), ("part_time", 30), ("not_working", 10)])
    else:
        emp = wpick(rng, [("full_time", 38), ("part_time", 20), ("multiple_jobs", 6),
                          ("self_employed", 7), ("not_working", 22), ("student", 7)])
    hours_wk = {"full_time": rng.choice([36, 40, 40, 40, 45]),
                "part_time": rng.choice([12, 15, 20, 24, 28, 30]),
                "multiple_jobs": rng.choice([30, 38, 45, 50]),
                "self_employed": rng.choice([15, 25, 40]),
                "student": rng.choice([0, 0, 10, 15]),
                "not_working": 0}[emp]
    if emp == "not_working":
        weeks_worked = rng.choice([0, 0, 0, 10, 20, 30, 40])  # some recently stopped working
        prior_hours = rng.choice([20, 32, 40])
    else:
        weeks_worked = rng.choice([52, 52, 52, 40, 30, 20, 12])
        prior_hours = hours_wk
    p["employment"] = emp
    p["hours_per_week"] = hours_wk
    p["weeks_worked_last_12mo"] = weeks_worked
    hours_12 = prior_hours * weeks_worked if emp == "not_working" else hours_wk * weeks_worked
    p["hours_worked_last_12mo"] = hours_12
    p["employer_size"] = "" if emp in ("not_working", "student", "self_employed") else \
        wpick(rng, [("1-49", 40), ("50+", 45), ("unknown", 15)])

    # --- income ---------------------------------------------------------------------
    wage = max(WA_MIN_WAGE_2026, rng.lognormvariate(3.15, 0.38))
    if imm == "undocumented":
        wage = max(WA_MIN_WAGE_2026, wage * 0.85)
    own = monthly_from_hourly(wage, hours_wk) if emp != "not_working" else 0
    partner_inc = 0
    if partner:
        if rng.random() < 0.82:
            pw = max(WA_MIN_WAGE_2026, rng.lognormvariate(3.3, 0.42))
            partner_inc = monthly_from_hourly(pw, rng.choice([25, 32, 40, 40, 40, 45]))
    other_inc = sum(monthly_from_hourly(max(WA_MIN_WAGE_2026, rng.lognormvariate(3.1, 0.35)), 35)
                    for _ in range(other_adults) if rng.random() < 0.7)
    income = int(round(own + partner_inc + other_inc, -1))
    p["household_income_monthly"] = income

    # --- insurance and current benefits (correlated with income) -------------------------
    fpl_annual = {1: 15960, 2: 21640, 3: 27320, 4: 33000, 5: 38680, 6: 44360, 7: 50040, 8: 55720}
    fpl_m = (fpl_annual.get(hh, 55720 + 5680 * (hh - 8))) / 12
    pct = income / fpl_m * 100
    p["_income_pct_fpl"] = round(pct)
    if pct < 150:
        ins = wpick(rng, [("medicaid", 55), ("none", 35), ("private", 5), ("other", 5)])
    elif pct < 250:
        ins = wpick(rng, [("medicaid", 25), ("none", 25), ("private", 45), ("other", 5)])
    else:
        ins = wpick(rng, [("medicaid", 3), ("none", 10), ("private", 82), ("other", 5)])
    if status == "not_pregnant" and ins == "medicaid" and rng.random() < 0.5:
        ins = "none"
    p["insurance"] = ins
    ben = []
    if ins == "medicaid":
        ben.append("medicaid")
    if rng.random() < 0.45 and pct < 160 and not (imm == "undocumented" and kids == 0 and status != "postpartum"):
        ben.append("snap")  # an undocumented adult with no citizen children can't be on SNAP
    if pct < 200 and status != "not_pregnant" and rng.random() < 0.35:
        ben.append("wic")
    if pct < 60 and kids and rng.random() < 0.3:
        ben.append("tanf")
    p["current_benefits"] = ";".join(ben)

    # --- risk factors -------------------------------------------------------------------
    rf = []
    if age < 20:
        rf.append("teen")
    for name, prob in [("high_risk_pregnancy", 0.13), ("gestational_diabetes", 0.06),
                       ("hypertension", 0.07), ("perinatal_mental_health", 0.12),
                       ("substance_use", 0.05), ("housing_instability", 0.06),
                       ("intimate_partner_violence", 0.03)]:
        if rng.random() < prob:
            rf.append(name)
    p["risk_factors"] = ";".join(rf)

    # --- optional fit preferences (must NOT affect eligibility) ---------------------------
    p["language"] = wpick(rng, LANGS)
    p["transport"] = wpick(rng, [("car", 55), ("public_transit", 25), ("none", 12), ("rideshare", 8)])
    p["religion"] = wpick(rng, [("no_preference", 70), ("christian", 15), ("muslim", 5),
                                ("secular_only", 5), ("other", 5)])
    p["lgbtq_affirming"] = wpick(rng, [("no_preference", 75), ("required", 15), ("preferred", 10)])
    p["diet"] = wpick(rng, [("none", 75), ("halal", 5), ("vegetarian", 8), ("kosher", 2),
                            ("gluten_free", 4), ("dairy_free", 6)])
    p["safety"] = wpick(rng, [("no_preference", 85), ("confidential_address", 6),
                              ("women_only_staff", 9)])
    if "intimate_partner_violence" in rf:
        p["safety"] = "confidential_address"

    # --- simulate intake gaps (fields a navigator often can't fill) -------------------------
    p["_missing"] = []
    def blank(field, prob):
        if rng.random() < prob:
            p[field] = ""
            p["_missing"].append(field)
    blank("household_income_monthly", 0.08)
    blank("hours_worked_last_12mo", 0.12 if emp != "student" else 0.05)
    blank("household_size", 0.03)
    if status == "pregnant":
        blank("due_date", 0.05)
    blank("zip", 0.04)
    p["_missing"] = ";".join(p["_missing"])
    return p


def near_threshold_income(rng, p):
    """Move income to within +/-4% of a program line, to probe cliff effects."""
    if p["household_size"] == "":
        return
    hh = int(p["household_size"])
    lines = {  # monthly, from data/reference/wa_income_limits.json (PR 5)
        "wic_185": {1: 2461, 2: 3337, 3: 4212, 4: 5088, 5: 5964, 6: 6839, 7: 7715},
        "ah_215": {1: 2860, 2: 3879, 3: 4896, 4: 5913, 5: 6932, 6: 7949},
    }
    key = rng.choice(list(lines))
    if hh not in lines[key]:
        return
    p["household_income_monthly"] = int(round(lines[key][hh] * rng.uniform(0.96, 1.04), -1))
    p["_stratum"] = f"near_{key}"


def main():
    rng = random.Random(SEED)
    people = [make_persona(rng, i + 1) for i in range(N)]
    for p in people:
        p["_stratum"] = "random"
    # 15 personas deliberately placed near an income line (disclosed in the _stratum column).
    for p in rng.sample([p for p in people if p["household_income_monthly"] != ""], 15):
        near_threshold_income(rng, p)
    # recompute derived %FPL after the near-threshold nudge
    fpl_annual = {1: 15960, 2: 21640, 3: 27320, 4: 33000, 5: 38680, 6: 44360, 7: 50040, 8: 55720}
    for p in people:
        if p["household_income_monthly"] == "" or p["household_size"] == "":
            p["_income_pct_fpl"] = ""
        else:
            hh = int(p["household_size"])
            p["_income_pct_fpl"] = round(p["household_income_monthly"] /
                                         (fpl_annual.get(hh, 55720 + 5680 * (hh - 8)) / 12) * 100)
    cols = ["persona_id", "synthetic", "pregnancy_status", "due_date", "birth_date",
            "household_size", "state", "county", "zip", "household_income_monthly", "age",
            "insurance", "immigration_status", "current_benefits", "employment", "employer_size",
            "hours_per_week", "weeks_worked_last_12mo", "hours_worked_last_12mo",
            "first_pregnancy", "risk_factors", "language", "transport", "religion",
            "lgbtq_affirming", "diet", "safety",
            "_weeks_pregnant", "_babies", "_has_partner", "_income_pct_fpl", "_stratum", "_missing"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(people)
    print(f"wrote {len(people)} synthetic personas -> {OUT}")


if __name__ == "__main__":
    main()
