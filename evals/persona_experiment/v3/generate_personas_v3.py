"""Run 3: generate 100 NEW synthetic Washington personas using the survey v3 fields.

Adds the needs layer (help_wanted, Hunger Vital Sign items, transport barrier), expanded housing
answers (doubled up, shelter, hotel/motel, no steady place, at risk), child special health needs,
"declined" answers, and a 25-persona stratum modeled on the interview profiles (older parents,
3+ children, chronic conditions, doubled-up housing, one income, returning to work).

All rows are fictional. Seeded and reproducible:
    python3 evals/persona_experiment/v2/generate_personas_v2.py

Intake v2 changes from run 1 (see README):
- pregnancy_status adds `pregnancy_ended_no_birth` and `not_sure`; new `pregnancy_end_date`
- household is collected as `adults_in_household` + `children_ages` + `expected_babies`;
  each program derives its own household size
- income is split into `income_earned_monthly` / `income_other_monthly`, with `income_confidence`
- new: `breastfeeding`, `pfml_self_employed_opt_in`, `infant_insurance`, `minor_lives_with_parents`,
  `housing_status`; benefits list adds `ssi`, `public_housing`
- "not sure" answers are kept as `not_sure` (the engine treats them as missing)

Intake simplified 2026-12-05 (DECISIONS.md): the people are still drawn exactly as before (same seed, same random
stream), then `to_intake()` writes only the current form fields: one `household_income_monthly` (earned + other),
`transport` car / public_transit / none (rideshare -> none), and no pregnancy end date, baby's insurance, hours worked,
self-employed opt-in or ride-barrier answers.
"""
import csv
import datetime as dt
import random
from pathlib import Path

SEED = 20261206
REF_DATE = dt.date(2026, 12, 4)
N = 100
OUT = Path(__file__).resolve().parents[2] / "personas" / "synthetic_wa_personas_run3_100.csv"

COUNTY_ZIPS = {
    "King": ["98101", "98118", "98168", "98003", "98030"], "Pierce": ["98402", "98405", "98444"],
    "Snohomish": ["98201", "98204"], "Spokane": ["99201", "99207"], "Clark": ["98660", "98682"],
    "Yakima": ["98901", "98902"], "Thurston": ["98501"], "Whatcom": ["98225"], "Kitsap": ["98337"],
    "Benton": ["99336"], "Franklin": ["99301"], "Grant": ["98837"], "Cowlitz": ["98632"],
    "Skagit": ["98273"], "Chelan": ["98801"], "Grays Harbor": ["98520"], "Clallam": ["98362"],
    "Walla Walla": ["99362"], "Okanogan": ["98841"], "Whitman": ["99163"],
}
COUNTY_W = {"King": 28, "Pierce": 12, "Snohomish": 10, "Spokane": 7, "Clark": 7, "Yakima": 5, "Thurston": 4,
            "Whatcom": 3, "Kitsap": 3, "Benton": 3, "Franklin": 2, "Grant": 2, "Cowlitz": 2, "Skagit": 2,
            "Chelan": 1, "Grays Harbor": 1, "Clallam": 1, "Walla Walla": 1, "Okanogan": 1, "Whitman": 1}
IMM = [("us_citizen", 66), ("lpr_5yr_plus", 5), ("lpr_under_5yr", 4), ("refugee_asylee", 2),
       ("other_lawfully_present", 3), ("daca", 1), ("undocumented", 7), ("prefer_not_to_say", 12)]
LANGS = [("English", 70), ("Spanish", 16), ("Vietnamese", 3), ("Russian", 2), ("Somali", 2), ("Chinese", 2),
         ("Tagalog", 2), ("Ukrainian", 2), ("Marshallese", 1)]
MIN_WAGE = 17.13  # WA 2026 minimum wage, plausibility floor only
FPL = {1: 15960, 2: 21640, 3: 27320, 4: 33000, 5: 38680, 6: 44360, 7: 50040, 8: 55720}


def fpl_m(n):
    return FPL.get(n, 55720 + 5680 * (n - 8)) / 12


def w(rng, pairs):
    a, b = zip(*pairs)
    return rng.choices(a, weights=b, k=1)[0]


def mo(wage, hrs):
    return wage * hrs * 52 / 12


def persona(rng, i, profile=False):
    p = {"persona_id": f"SYN3-WA-{i:03d}", "synthetic": "TRUE"}
    st = "postpartum" if profile and rng.random() < 0.5 else "pregnant" if profile else w(rng, [("pregnant", 52), ("postpartum", 33), ("pregnancy_ended_no_birth", 5),
                 ("not_pregnant", 6), ("not_sure", 4)])
    p["pregnancy_status"] = st
    p["due_date"] = p["birth_date"] = p["pregnancy_end_date"] = ""
    p["expected_babies"] = ""
    weeks = ""
    if st == "pregnant":
        weeks = rng.randint(5, 39)
        p["due_date"] = (REF_DATE + dt.timedelta(days=(40 - weeks) * 7)).isoformat()
        p["expected_babies"] = w(rng, [("1", 92), ("2", 3), ("not_sure", 5)])
    elif st == "postpartum":
        p["birth_date"] = (REF_DATE - dt.timedelta(days=rng.randint(3, 540))).isoformat()
    elif st == "pregnancy_ended_no_birth":
        p["pregnancy_end_date"] = (REF_DATE - dt.timedelta(days=rng.randint(10, 420))).isoformat()
    p["_weeks_pregnant"] = weeks

    age = int(min(44, max(18, rng.gauss(29, 5.5))))
    if rng.random() < 0.06:
        age = rng.randint(15, 17)
    if profile:
        age = rng.randint(30, 42)
    p["age"] = age
    p["minor_lives_with_parents"] = ("TRUE" if rng.random() < 0.75 else "FALSE") if age < 18 else ""
    partner = rng.random() < (0.2 if age < 18 else 0.62)
    if profile:
        partner = rng.random() < 0.3  # mostly one income
    adults = 1 + int(partner)
    if age < 18 and p["minor_lives_with_parents"] == "TRUE":
        adults += rng.randint(1, 2)
    elif rng.random() < 0.08:
        adults += 1
    first = rng.random() < (0.9 if age < 22 else 0.38) and not profile
    p["first_pregnancy"] = "TRUE" if first else "FALSE"
    nkids = rng.choices([3, 4, 5], [55, 30, 15])[0] if profile else rng.choices([1, 2, 3, 4], [50, 30, 13, 7])[0]
    kids = [] if first else sorted(rng.randint(1, 15) for _ in range(nkids))
    if st == "postpartum":
        baby_age = (REF_DATE - dt.date.fromisoformat(p["birth_date"])).days // 365
        kids = sorted(kids + [baby_age])
    p["adults_in_household"] = adults
    p["children_ages"] = ";".join(map(str, kids))

    county = w(rng, list(COUNTY_W.items()))
    p.update(state="WA", county=county, zip=rng.choice(COUNTY_ZIPS[county]))
    imm = w(rng, IMM)
    p["immigration_status"] = imm

    if age < 18:
        emp = w(rng, [("student", 60), ("part_time", 30), ("not_working", 10)])
    else:
        emp = w(rng, [("full_time", 38), ("part_time", 20), ("multiple_jobs", 6), ("self_employed", 7),
                      ("not_working", 22), ("student", 7)])
    if profile:
        emp = w(rng, [("part_time", 40), ("full_time", 30), ("not_working", 30)])  # returning to work
    hw = {"full_time": rng.choice([36, 40, 40, 45]), "part_time": rng.choice([12, 15, 20, 24, 28, 30]),
          "multiple_jobs": rng.choice([30, 38, 45, 50]), "self_employed": rng.choice([15, 25, 40]),
          "student": rng.choice([0, 0, 10, 15]), "not_working": 0}[emp]
    if emp == "not_working":
        wk = rng.choice([0, 0, 0, 10, 20, 30, 40])
        hrs12 = wk * rng.choice([20, 32, 40])
    else:
        wk = rng.choice([52, 52, 52, 40, 30, 20, 12])
        hrs12 = hw * wk
    p.update(employment=emp, hours_per_week=hw, weeks_worked_last_12mo=wk, hours_worked_last_12mo=hrs12)
    p["pfml_self_employed_opt_in"] = w(rng, [("no", 70), ("yes", 10), ("not_sure", 20)]) if emp == "self_employed" else ""

    wage = max(MIN_WAGE, rng.lognormvariate(3.15, 0.38)) * (0.85 if imm == "undocumented" else 1)
    wage = max(MIN_WAGE, wage)
    earned = mo(wage, hw) if emp != "not_working" else 0
    if partner and rng.random() < 0.82:
        earned += mo(max(MIN_WAGE, rng.lognormvariate(3.3, 0.42)), rng.choice([25, 32, 40, 40, 45]))
    for _ in range(adults - 1 - int(partner)):
        if rng.random() < 0.7:
            earned += mo(max(MIN_WAGE, rng.lognormvariate(3.1, 0.35)), 35)
    other = rng.choice([0, 0, 0, 0, 0, 150, 300, 600, 900])  # child support, SSI, unemployment etc.
    p["income_earned_monthly"] = int(round(earned, -1))
    p["income_other_monthly"] = other
    p["income_confidence"] = w(rng, [("exact", 55), ("estimate", 37), ("not_sure", 8)])

    hh = adults + len(kids) + (1 if st == "pregnant" else 0)
    pct = (p["income_earned_monthly"] + other) / fpl_m(hh) * 100
    p["_income_pct_fpl"] = round(pct)
    if pct < 150:
        ins = w(rng, [("medicaid", 55), ("none", 35), ("private", 5), ("other", 5)])
    elif pct < 250:
        ins = w(rng, [("medicaid", 25), ("none", 25), ("private", 45), ("other", 5)])
    else:
        ins = w(rng, [("medicaid", 3), ("none", 10), ("private", 82), ("other", 5)])
    p["insurance"] = ins
    p["infant_insurance"] = ""
    if st == "postpartum":
        p["infant_insurance"] = w(rng, [("medicaid", 45 if pct < 300 else 5), ("private", 40 if pct > 150 else 10),
                                        ("none", 8), ("not_sure", 10)])
    ben = []
    if ins == "medicaid":
        ben.append("medicaid")
    if rng.random() < 0.5 and pct < 190 and not (imm == "undocumented" and not kids):
        ben.append("snap")
    if pct < 200 and st in ("pregnant", "postpartum") and rng.random() < 0.35:
        ben.append("wic")
    if pct < 50 and kids and rng.random() < 0.3:
        ben.append("tanf")
    if rng.random() < 0.03 and pct < 150 and imm in ("us_citizen", "lpr_5yr_plus", "refugee_asylee"):
        ben.append("ssi")  # SSI is means-tested and limited to citizens / qualified non-citizens
    if pct < 100 and rng.random() < 0.1:
        ben.append("public_housing")
    p["current_benefits"] = ";".join(ben)
    p["breastfeeding"] = w(rng, [("yes", 55), ("no", 35), ("not_sure", 10)]) if st == "postpartum" else ""

    rf = []
    for name, prob in [("high_risk_pregnancy", 0.13), ("gestational_diabetes", 0.06), ("hypertension", 0.07),
                       ("perinatal_mental_health", 0.14), ("substance_use", 0.05), ("intimate_partner_violence", 0.03)]:
        if rng.random() < prob:
            rf.append(name)
    if age < 20:
        rf.append("teen")
    p["risk_factors"] = ";".join(rf)
    p["housing_status"] = w(rng, [("stable", 78), ("at_risk", 8), ("doubled_up", 6 if pct < 200 else 2),
                                  ("shelter", 2 if pct < 150 else 0), ("hotel_motel", 1), ("no_steady_place", 1 if pct < 150 else 0),
                                  ("declined", 4)])
    if profile:
        p["housing_status"] = w(rng, [("doubled_up", 50), ("at_risk", 20), ("stable", 30)])
    if profile and rng.random() < 0.7:
        rf.append(w(rng, [("diabetes", 50), ("hypertension", 30), ("asthma", 20)]))
        p["risk_factors"] = ";".join(rf)
    # ---- needs layer (ranking only) ----
    food_hard = pct < 130 or (pct < 200 and rng.random() < 0.4)
    hvs = lambda: w(rng, [("often", 30), ("sometimes", 50), ("never", 20)]) if food_hard else w(rng, [("sometimes", 10), ("never", 90)])
    p["hvs_worried_food"], p["hvs_food_ran_out"] = hvs(), hvs()
    if rng.random() < 0.05:
        p["hvs_worried_food"] = p["hvs_food_ran_out"] = "declined"
    p["transport_barrier"] = w(rng, [("yes", 30), ("no", 65), ("declined", 5)]) if pct < 200 else w(rng, [("yes", 5), ("no", 95)])
    p["child_special_health_needs"] = ""
    if st == "postpartum" or kids:
        p["child_special_health_needs"] = w(rng, [("yes", 12 if profile else 6), ("no", 82), ("not_sure", 6)])
    want = []
    weights = {"food": 30 if food_hard else 5, "housing": 60 if p["housing_status"] not in ("stable", "declined") else 4,
               "health_coverage": 35 if ins == "none" else 8, "money": 25 if pct < 150 else 6,
               "childcare": 40 if profile or (kids and emp != "not_working") else 8,
               "transportation": 30 if p["transport_barrier"] == "yes" else 3, "baby_supplies": 25 if st in ("pregnant", "postpartum") and pct < 250 else 5,
               "utilities": 15 if pct < 150 else 3, "phone_internet": 8, "emotional_support": 30 if "perinatal_mental_health" in rf else 6,
               "time_off_work": 25 if st == "pregnant" and emp in ("full_time", "part_time", "multiple_jobs") else 3,
               "pregnancy_and_parenting_support": 20 if first else 8, "child_health": 50 if p["child_special_health_needs"] == "yes" else 2}
    for need, wt in weights.items():
        if rng.random() < wt / 100:
            want.append(need)
    p["help_wanted"] = ";".join(want[:4]) if rng.random() > 0.05 else "declined"

    p["language"] = w(rng, LANGS)
    p["transport"] = w(rng, [("car", 55), ("public_transit", 25), ("none", 12), ("rideshare", 8)])
    p["religion"] = w(rng, [("no_preference", 70), ("christian", 15), ("muslim", 5), ("secular_only", 5), ("other", 5)])
    p["lgbtq_affirming"] = w(rng, [("no_preference", 75), ("required", 15), ("preferred", 10)])
    p["diet"] = w(rng, [("none", 75), ("halal", 5), ("vegetarian", 8), ("kosher", 2), ("gluten_free", 4), ("dairy_free", 6)])
    p["safety"] = "confidential_address" if "intimate_partner_violence" in rf else \
        w(rng, [("no_preference", 85), ("confidential_address", 6), ("women_only_staff", 9)])

    # intake gaps: "not sure" answers and skipped questions
    miss = []
    if p["income_confidence"] == "not_sure":
        p["income_earned_monthly"] = p["income_other_monthly"] = ""
        miss.append("income")
    elif rng.random() < 0.04:
        p["income_earned_monthly"] = p["income_other_monthly"] = "declined"
        miss.append("income_declined")
    if p["immigration_status"] == "prefer_not_to_say":
        p["immigration_status"] = "declined"  # survey v3: Decline is a normal answer
    if rng.random() < 0.10 and emp not in ("student", "not_working"):
        p["hours_worked_last_12mo"] = "not_sure"
        miss.append("hours_worked_last_12mo")
    if rng.random() < 0.05 and kids:
        p["children_ages"] = "not_sure"
        miss.append("children_ages")
    if st == "pregnant" and rng.random() < 0.05:
        p["due_date"] = ""
        miss.append("due_date")
    p["_missing"] = ";".join(miss)
    p["_stratum"] = "interview_profile" if profile else "random"
    return p


def add_kaiser_gap_fields(people):
    """Fields added after comparing survey v3 with Kaiser's screener (financial strain, rent, home problems,
    daily rides, follow-up, new help_wanted codes). A separate RNG so every earlier answer stays the same."""
    rng = random.Random(SEED + 1)
    for p in people:
        pct = p.get("_income_pct_fpl")
        low = pct == "" or pct < 200
        p["financial_strain"] = w(rng, [("very_hard", 30), ("somewhat_hard", 40), ("not_hard", 25), ("declined", 5)]) if low \
            else w(rng, [("very_hard", 3), ("somewhat_hard", 17), ("not_hard", 78), ("declined", 2)])
        hs = p["housing_status"]
        p["rent_late_12mo"] = (w(rng, [("yes", 65), ("no", 30), ("declined", 5)]) if hs == "at_risk" else
                               w(rng, [("yes", 18 if low else 3), ("no", 72), ("not_applicable", 6), ("declined", 4)])) \
            if hs in ("stable", "at_risk") else ""
        probs = []
        if hs not in ("shelter", "no_steady_place"):
            for name, pr in [("pests", 0.10), ("mold", 0.09), ("lead", 0.02), ("no_heat", 0.05), ("stove", 0.03),
                             ("smoke_alarm", 0.05), ("water_leaks", 0.07)]:
                if rng.random() < pr * (1.6 if low else 0.6):
                    probs.append(name)
            probs = probs or ["none"]
            if rng.random() < 0.04:
                probs = ["declined"]
        p["home_problems"] = ";".join(probs)
        p["transport_barrier_daily"] = ("yes" if rng.random() < 0.6 else "no") if p["transport_barrier"] == "yes" \
            else w(rng, [("yes", 12 if low else 3), ("no", 85), ("declined", 3)])
        if p["help_wanted"] != "declined":
            want = [x for x in p["help_wanted"].split(";") if x]
            for need, wt in [("social_connection", 0.08), ("employment", 0.10 if p["employment"] == "not_working" else 0.03),
                             ("caregiver_support", 0.03), ("pet_care", 0.03),
                             ("home_repair_safety", 0.4 if [x for x in probs if x not in ("none", "declined")] else 0),
                             ("legal_help", 0.3 if p["rent_late_12mo"] == "yes" else 0.02)]:
                if len(want) < 4 and rng.random() < wt:
                    want.append(need)
            p["help_wanted"] = ";".join(want) if want else "none_right_now"
        p["followup_preference"] = "" if p["help_wanted"] == "none_right_now" else \
            w(rng, [("navigator_call", 35), ("text", 35), ("client_calls", 15), ("self_serve_online", 10), ("declined", 5)])


REMOVED = ("pregnancy_end_date", "hours_per_week", "weeks_worked_last_12mo", "hours_worked_last_12mo",
           "pfml_self_employed_opt_in", "infant_insurance", "transport_barrier", "transport_barrier_daily")


def to_intake(p):
    """Draw-time fields -> the simplified intake (2026-12-05). The draw itself is unchanged."""
    out = {}
    for k, v in p.items():
        if k in REMOVED or k == "income_other_monthly":
            continue
        if k == "income_earned_monthly":
            e, o = v, p["income_other_monthly"]
            out["household_income_monthly"] = e + int(o or 0) if isinstance(e, int) else e
            continue
        if k == "transport" and v == "rideshare":
            v = "none"
        if k == "_missing":
            v = ";".join(m for m in v.split(";") if m != "hours_worked_last_12mo") if isinstance(v, str) else v
        out[k] = v
    return out


def main():
    rng = random.Random(SEED)
    people = [persona(rng, i + 1, profile=(i >= 75)) for i in range(N)]  # last 25 = interview-profile stratum
    # 15 personas nudged to within +/-4% of an income line, to keep probing cliffs (disclosed in _stratum)
    lines = {"ah_215": 2.15, "wic_185": 1.85, "bf_200": 2.00, "lifeline_135": 1.35}
    for p in rng.sample([q for q in people if q["income_earned_monthly"] not in ("", "declined") and q["_stratum"] == "random"], 12):
        key = rng.choice(list(lines))
        kids = [] if p["children_ages"] in ("", "not_sure") else p["children_ages"].split(";")
        hh = int(p["adults_in_household"]) + len(kids)
        if key in ("ah_215", "wic_185") and p["pregnancy_status"] == "pregnant":
            hh += 1
        target = fpl_m(hh) * lines[key] * rng.uniform(0.96, 1.04)
        p["income_earned_monthly"] = int(round(max(0, target - int(p["income_other_monthly"] or 0)), -1))
        p["_stratum"] = f"near_{key}"
    for p in people:
        if p["income_earned_monthly"] in ("", "declined") or p["children_ages"] == "not_sure":
            p["_income_pct_fpl"] = ""
        else:
            kids = [k for k in p["children_ages"].split(";") if k]
            hh = int(p["adults_in_household"]) + len(kids) + (1 if p["pregnancy_status"] == "pregnant" else 0)
            p["_income_pct_fpl"] = round((p["income_earned_monthly"] + int(p["income_other_monthly"])) / fpl_m(hh) * 100)
    add_kaiser_gap_fields(people)
    people = [to_intake(p) for p in people]
    cols = list(people[0].keys())
    cols = [c for c in cols if not c.startswith("_")] + [c for c in cols if c.startswith("_")]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(people)
    print(f"wrote {len(people)} synthetic personas -> {OUT}")


if __name__ == "__main__":
    main()
