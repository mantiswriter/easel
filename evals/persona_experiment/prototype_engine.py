"""PROTOTYPE deterministic eligibility evaluator for the five Washington demo programs.

Lane D experiment code, not the Lane B engine. It hard-codes thresholds from PR 5
(data/reference/wa_income_limits.json) so the experiment can run before rule JSON
with verbatim quotes exists. Lane B can lift the logic; the numbers must move to
reviewed rule files with `source_quote` before anything ships.

No LLM, no randomness: same intake + same scenario -> same result.

Statuses:
  eligible_now   qualifies today on the facts given
  eligible_later qualifies from a future date or after one step (date or step in `starts`)
  not_eligible   fails a rule
  missing_info   can't decide until the client answers `missing_fields`
  needs_review   the client's facts are known but our verified rules don't settle it
"""
import datetime as dt

REF_DATE = dt.date(2026, 12, 4)

# ---- thresholds (monthly USD) ----------------------------------------------------------
FPL_ANNUAL_2026 = {1: 15960, 2: 21640, 3: 27320, 4: 33000, 5: 38680, 6: 44360, 7: 50040, 8: 55720}
FPL_EACH_ADDITIONAL = 5680

AH_CHART_215 = {1: 2860, 2: 3879, 3: 4896, 4: 5913, 5: 6932, 6: 7949}          # hca-income-standards-2026-04
WIC_185 = {1: 2461, 2: 3337, 3: 4212, 4: 5088, 5: 5964, 6: 6839, 7: 7715}      # doh-wic-eligibility
BF_130_FY2026 = {1: 1696, 2: 2292, 3: 2888, 4: 3483, 5: 4079, 6: 4675, 7: 5271, 8: 5867}  # wac-388-478-0060 (10/1/2025)
BF_130_FY2027 = {1: 1729, 2: 2345, 3: 2960, 4: 3575, 5: 4191, 6: 4806, 7: 5421, 8: 6037}  # usda-snap-cola-fy2027
BF_130_FY2027_EACH_ADDITIONAL = 616
BF_CE_200 = {1: 2660, 2: 3607, 3: 4553, 4: 5500, 5: 6447, 6: 7393, 7: 8340, 8: 9287, 9: 10233, 10: 11180}  # dshs-eaz-basic-food-ce (PR 5)
BF_CE_200_EACH_ADDITIONAL = 947
PFML_MIN_HOURS = 820                                                            # rcw-50a-15-010

SCENARIOS = {
    "baseline": dict(ah="chart_215", bf="ce_200", hr1="review"),
    "ah_210": dict(ah="statutory_210", bf="ce_200", hr1="review"),
    "bf_non_ce_130": dict(ah="chart_215", bf="wac_130_fy2026", hr1="review"),
    "bf_non_ce_130_fy2027": dict(ah="chart_215", bf="usda_130_fy2027", hr1="review"),
    "hr1_lawfully_present_ok": dict(ah="chart_215", bf="ce_200", hr1="eligible"),
    "hr1_lawfully_present_out": dict(ah="chart_215", bf="ce_200", hr1="ineligible"),
}

SRC = {
    "wac-182-505-0115": "https://app.leg.wa.gov/wac/default.aspx?cite=182-505-0115",
    "hca-income-standards-2026-04": "https://www.hca.wa.gov/assets/free-or-low-cost/income-standards-20260401.pdf",
    "hca-apc-webinar-2026-03": "https://www.hca.wa.gov/assets/free-or-low-cost/fpo-apc-webinar-march-2026.pdf",
    "doh-wic-eligibility": "https://doh.wa.gov/you-and-your-family/wic/wic-eligibility",
    "cfr-7-246-7": "https://www.ecfr.gov/current/title-7/subtitle-B/chapter-II/subchapter-A/part-246/subpart-C/section-246.7",
    "wac-388-478-0060": "https://app.leg.wa.gov/wac/default.aspx?cite=388-478-0060",
    "usda-snap-cola-fy2027": "https://www.usda.gov/sites/default/files/guidance-documents/fna.snap-cola2027.pdf",
    "dshs-eaz-basic-food-ce": "https://www.dshs.wa.gov/book/export/html/823",
    "wac-388-414-0001": "https://app.leg.wa.gov/wac/default.aspx?cite=388-414-0001",
    "dshs-hr1-impact-2025": "https://www.dshs.wa.gov/sites/default/files/H.R.1%20Impact%20Infographics%20for%20DSHS%20%2810.21.25%29.pdf",
    "rcw-50a-15-010": "https://app.leg.wa.gov/RCW/default.aspx?cite=50A.15.010",
    "pfml-faq-eligibility": "https://paidleave.wa.gov/question/who-is-eligible-for-paid-family-and-medical-leave-can-part-time-or-seasonal-employees-take-leave/",
    "hca-mss-icm-bg-2026-01": "https://www.hca.wa.gov/assets/billers-and-providers/MSS-ICM-bg-20260101.pdf",
    "hhs-fpl-2026": "https://www.govinfo.gov/content/pkg/FR-2026-01-15/html/2026-00755.htm",
}

PROGRAMS = ["apple_health_pregnancy", "wic", "basic_food", "paid_family_leave", "first_steps"]
NON_CITIZEN_LAWFUL = {"lpr_5yr_plus", "lpr_under_5yr", "refugee_asylee", "other_lawfully_present", "daca"}


# ---- helpers -------------------------------------------------------------------------
def fpl_monthly(hh):
    annual = FPL_ANNUAL_2026.get(hh, FPL_ANNUAL_2026[8] + FPL_EACH_ADDITIONAL * (hh - 8))
    return annual / 12


def _int(v):
    return None if v in ("", None) else int(v)


def _date(v):
    return None if v in ("", None) else dt.date.fromisoformat(v)


def _list(v):
    return [x for x in (v or "").split(";") if x]


def end_of_month_after(d, months):
    """Last day of the month that is `months` months after d's month."""
    y, m = d.year, d.month + months
    y += (m - 1) // 12
    m = (m - 1) % 12 + 1
    nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
    return nxt - dt.timedelta(days=1)


def add_years(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:
        return d.replace(year=d.year + n, day=28)


def min_household(p, count_unborn=True):
    """Smallest household the facts allow: applicant + baby (born or unborn) if pregnant/postpartum."""
    st = p.get("pregnancy_status")
    if st == "postpartum" or (st == "pregnant" and count_unborn):
        return 2
    return 1


def resolve_hh(p, inc, limit_fn, count_unborn=True):
    """If household size is unknown but income passes even at the smallest possible household,
    the answer doesn't depend on household size. Returns (hh, inferred_flag) or (None, None)."""
    hh = _int(p.get("household_size"))
    if hh is not None:
        return hh, None
    if inc is None:
        return None, None
    mh = min_household(p, count_unborn)
    if inc <= limit_fn(mh)[0]:
        return mh, "household_size_not_needed"
    return None, None


def result(program, status, rules, note="", starts="", missing=(), flags=()):
    return {"program": program, "status": status, "starts": starts,
            "missing_fields": ";".join(missing), "rule_ids": ";".join(r[0] for r in rules),
            "source_ids": ";".join(dict.fromkeys(r[1] for r in rules)), "note": note,
            "flags": ";".join(flags)}


def ah_limit(hh, mode):
    flags = []
    if mode == "statutory_210":
        return round(fpl_monthly(hh) * 2.10), ["ah_210_computed"]
    if hh in AH_CHART_215:
        return AH_CHART_215[hh], flags
    return round(fpl_monthly(hh) * 2.15), ["ah_chart_stops_at_6_derived"]


def wic_limit(hh):
    if hh in WIC_185:
        return WIC_185[hh], []
    return round(fpl_monthly(hh) * 1.85), ["wic_table_stops_at_7_derived"]


def bf_limit(hh, mode):
    if mode == "wac_130_fy2026":
        if hh in BF_130_FY2026:
            return BF_130_FY2026[hh], ["bf_table_may_be_stale"]
        return round(fpl_monthly(hh) * 1.30), ["bf_table_may_be_stale", "bf_derived"]
    if mode == "usda_130_fy2027":
        if hh in BF_130_FY2027:
            return BF_130_FY2027[hh], []
        return BF_130_FY2027[8] + BF_130_FY2027_EACH_ADDITIONAL * (hh - 8), []
    if mode == "ce_200":
        if hh in BF_CE_200:
            return BF_CE_200[hh], []
        return BF_CE_200[10] + BF_CE_200_EACH_ADDITIONAL * (hh - 10), []
    raise ValueError(mode)


# ---- programs --------------------------------------------------------------------------
def apple_health(p, sc):
    prog = "apple_health_pregnancy"
    st = p["pregnancy_status"]
    rules = [("ah-wa-category-001", "wac-182-505-0115")]
    ins, ben = p.get("insurance", ""), _list(p.get("current_benefits"))
    on_ah = ins == "medicaid" or "medicaid" in ben
    flags = []
    age = _int(p.get("age"))
    if age is not None and age < 19:
        flags.append("minor_household_composition_unclear")
    if st == "not_pregnant":
        return result(prog, "not_eligible", rules,
                      "Pregnancy/after-pregnancy coverage needs a current or recent pregnancy. "
                      "No field records a pregnancy that ended without a live birth.", flags=flags)
    if st == "postpartum":
        bd = _date(p.get("birth_date"))
        if bd is None:
            return result(prog, "missing_info", rules, missing=["birth_date"], flags=flags)
        window_end = end_of_month_after(bd, 12)
        if REF_DATE > window_end:
            return result(prog, "not_eligible", rules,
                          f"12-month after-pregnancy period ended {window_end}.", flags=flags)
        if on_ah:
            return result(prog, "eligible_now", rules,
                          f"Already enrolled; continuous coverage through {window_end}.",
                          flags=flags + ["already_enrolled"])
    elif on_ah:
        return result(prog, "eligible_now", rules, "Already enrolled.", flags=flags + ["already_enrolled"])
    inc = _int(p.get("household_income_monthly"))
    hh, inf = resolve_hh(p, inc, lambda n: ah_limit(n, sc["ah"]))
    missing = [f for f, v in (("household_size", hh), ("household_income_monthly", inc)) if v is None]
    if missing:
        return result(prog, "missing_info", rules, missing=missing, flags=flags)
    flags += [inf] if inf else []
    lim, lf = ah_limit(hh, sc["ah"])
    rules.append(("ah-wa-income-001", "hca-income-standards-2026-04"))
    rules.append(("ah-wa-immigration-001", "wac-182-505-0115"))
    if inc <= lim:
        note = f"Income ${inc} <= ${lim} for household of {hh} (unborn counted). Immigration status not required."
        if st == "postpartum":
            note += f" Can apply within the 12-month period ending {end_of_month_after(_date(p['birth_date']), 12)}."
        if ins == "private":
            note += " Has private insurance; Apple Health can still apply."
        return result(prog, "eligible_now", rules, note, flags=flags + lf)
    return result(prog, "not_eligible", rules, f"Income ${inc} > ${lim} for household of {hh}.", flags=flags + lf)


def wic(p, sc, ah_res):
    prog = "wic"
    st = p["pregnancy_status"]
    rules = [("wic-category-001", "cfr-7-246-7")]
    ben = _list(p.get("current_benefits"))
    flags = ["already_enrolled"] if "wic" in ben else []
    if st == "not_pregnant":
        return result(prog, "missing_info", rules,
                      "Not pregnant; WIC could still apply to children under 5, but children's ages are not collected.",
                      missing=["children_ages"], flags=flags)
    if st == "postpartum":
        bd = _date(p.get("birth_date"))
        if bd is None:
            return result(prog, "missing_info", rules, missing=["birth_date"], flags=flags)
        months = (REF_DATE - bd).days / 30.44
        who = ("parent (postpartum <6 mo) and infant" if months < 6 else
               "infant (parent only if breastfeeding; not collected)" if months < 12 else
               "child under 5")
        flags.append("categorical_windows_not_verified_in_pr5")
    else:
        who = "pregnant applicant"
    inc = _int(p.get("household_income_monthly"))
    hh, inf = resolve_hh(p, inc, wic_limit)
    flags += [inf] if inf else []
    adjunct = [b for b in ("snap", "tanf", "medicaid") if b in ben] or (["medicaid"] if p.get("insurance") == "medicaid" else [])
    if adjunct:
        rules.append(("wic-adjunctive-001", "cfr-7-246-7"))
        return result(prog, "eligible_now", rules,
                      f"Adjunctively income-eligible via {', '.join(adjunct)}. Covers: {who}. Citizenship not required.",
                      flags=flags)
    missing = [f for f, v in (("household_size", hh), ("household_income_monthly", inc)) if v is None]
    if missing:
        return result(prog, "missing_info", rules, f"Covers: {who}.", missing=missing, flags=flags)
    lim, lf = wic_limit(hh)
    rules.append(("wic-wa-income-001", "doh-wic-eligibility"))
    if inc <= lim:
        return result(prog, "eligible_now", rules,
                      f"Income ${inc} <= ${lim} for household of {hh}. Covers: {who}.", flags=flags + lf)
    if ah_res["status"] == "eligible_now":
        rules.append(("wic-adjunctive-001", "cfr-7-246-7"))
        return result(prog, "eligible_later", rules,
                      f"Income ${inc} > WIC ${lim}, but Apple Health-eligible; once enrolled, adjunctively eligible. Covers: {who}.",
                      starts="after Apple Health enrollment", flags=flags + lf + ["eligibility_chain"])
    return result(prog, "not_eligible", rules, f"Income ${inc} > ${lim} for household of {hh}.", flags=flags + lf)


def basic_food(p, sc):
    prog = "basic_food"
    st, imm = p["pregnancy_status"], p.get("immigration_status", "")
    rules = [("bf-wa-ce-001", "wac-388-414-0001"), ("bf-wa-ce-002", "dshs-eaz-basic-food-ce")]
    ben = _list(p.get("current_benefits"))
    flags = ["already_enrolled"] if "snap" in ben else []
    if sc["bf"] == "usda_130_fy2027":
        rules = [("bf-wa-income-001", "usda-snap-cola-fy2027")]
    elif sc["bf"] == "wac_130_fy2026":
        rules = [("bf-wa-income-001", "wac-388-478-0060")]
    inc = _int(p.get("household_income_monthly"))
    hh, inf = resolve_hh(p, inc, lambda n: bf_limit(n, sc["bf"]), count_unborn=False)
    if inf and st == "pregnant":
        hh += 1  # resolve_hh returned a SNAP-sized household; add the unborn back (subtracted below)
    flags += [inf] if inf else []
    has_children = st == "postpartum" or p.get("first_pregnancy") == "FALSE"
    missing = [f for f, v in (("household_size", hh), ("household_income_monthly", inc)) if v is None]
    if imm == "prefer_not_to_say" or imm == "":
        missing.append("immigration_status")
    if missing:
        return result(prog, "missing_info", rules,
                      "Citizen household members can still be screened even if the applicant's status is unknown."
                      if "immigration_status" in missing else "", missing=missing, flags=flags)
    snap_hh = hh - 1 if st == "pregnant" else hh  # SNAP does not count the unborn child
    lim, lf = bf_limit(snap_hh, sc["bf"])
    income_ok = inc <= lim
    income_note = (f"Gross ${inc} {'<=' if income_ok else '>'} ${lim} for SNAP household of {snap_hh}"
                   f"{' (unborn not counted)' if st == 'pregnant' else ''}.")
    if sc["bf"] == "ce_200" and income_ok:
        income_note += " Categorically eligible: gross/net/resource tests waived; income still sets the benefit amount."
    elif income_ok:
        income_note += " Net income test not evaluated (deductions not collected)."
    if imm == "undocumented":
        rules.append(("bf-immigration-001", "dshs-hr1-impact-2025"))
        if has_children and income_ok:
            return result(prog, "needs_review", rules,
                          "Applicant not eligible; citizen children may qualify (mixed-status household, prorated income). " + income_note,
                          flags=flags + lf + ["mixed_status_household"])
        return result(prog, "not_eligible", rules, "Applicant not eligible on immigration status. " + income_note, flags=flags + lf)
    if imm in NON_CITIZEN_LAWFUL:
        rules.append(("bf-immigration-001", "dshs-hr1-impact-2025"))
        if not income_ok:
            return result(prog, "not_eligible", rules, income_note, flags=flags + lf)
        if sc["hr1"] == "review":
            return result(prog, "needs_review", rules,
                          f"Income passes, but non-citizen ({imm}) SNAP rules changed under H.R.1 and are not yet verified. " + income_note,
                          flags=flags + lf + ["hr1_unverified"])
        if sc["hr1"] == "ineligible":
            return result(prog, "not_eligible", rules, "Scenario: H.R.1 excludes this status. " + income_note, flags=flags + lf)
    if income_ok:
        return result(prog, "eligible_now", rules, income_note, flags=flags + lf)
    return result(prog, "not_eligible", rules, income_note, flags=flags + lf)


def paid_leave(p, sc):
    prog = "paid_family_leave"
    st, emp = p["pregnancy_status"], p.get("employment", "")
    rules = [("pfml-wa-hours-001", "rcw-50a-15-010")]
    flags = ["qualifying_period_approximated_as_last_12mo"]
    if st == "not_pregnant":
        return result(prog, "not_eligible", rules, "No birth or bonding event recorded.", flags=flags)
    if st == "postpartum":
        bd = _date(p.get("birth_date"))
        if bd is None:
            return result(prog, "missing_info", rules, missing=["birth_date"], flags=flags)
        if REF_DATE > add_years(bd, 1):
            return result(prog, "not_eligible", rules,
                          f"Bonding leave must be taken within 12 months of birth (ended {add_years(bd, 1)}).",
                          flags=flags + ["bonding_window_not_verified_in_pr5"])
    if emp == "self_employed":
        return result(prog, "missing_info", rules,
                      "Self-employed people are covered only if they opted in (not verified in PR 5).",
                      missing=["pfml_elective_coverage"], flags=flags)
    hrs = _int(p.get("hours_worked_last_12mo"))
    if hrs is None:
        return result(prog, "missing_info", rules, missing=["hours_worked_last_12mo"], flags=flags)
    rules.append(("pfml-wa-hours-faq-001", "pfml-faq-eligibility"))
    if hrs >= PFML_MIN_HOURS:
        if st == "pregnant":
            dd = _date(p.get("due_date"))
            note = f"{hrs} hours >= 820. Bonding leave from birth; medical leave for pregnancy incapacity may apply sooner."
            return result(prog, "eligible_later", rules, note, starts=dd.isoformat() if dd else "at birth (due date unknown)", flags=flags)
        return result(prog, "eligible_now", rules,
                      f"{hrs} hours >= 820. Bonding leave available until {add_years(_date(p['birth_date']), 1)}.", flags=flags)
    # can they reach 820 before the event?
    wk_hours = _int(p.get("hours_per_week")) or 0
    if st == "pregnant" and wk_hours > 0 and emp not in ("not_working",):
        dd = _date(p.get("due_date"))
        need_weeks = -(-(PFML_MIN_HOURS - hrs) // wk_hours)
        reach = REF_DATE + dt.timedelta(weeks=need_weeks)
        weeks_worked = _int(p.get("weeks_worked_last_12mo")) or 0
        if weeks_worked + need_weeks <= 52:  # no old hours roll off before then
            if dd and reach <= add_years(dd, 1):
                return result(prog, "eligible_later", rules,
                              f"{hrs} hours now; at {wk_hours} h/wk reaches 820 around {reach}. Bonding leave can start any time in the baby's first year.",
                              starts=max(reach, dd).isoformat(), flags=flags + ["projected_hours"])
    return result(prog, "not_eligible", rules, f"{hrs} hours < 820 in the past year.", flags=flags)


def first_steps(p, sc, ah_res):
    prog = "first_steps"
    st = p["pregnancy_status"]
    rules = [("fs-mss-icm-001", "hca-mss-icm-bg-2026-01")]
    flags = []
    if st == "not_pregnant":
        return result(prog, "not_eligible", rules, "MSS needs a pregnancy; ICM needs an infant.")
    if st == "postpartum":
        bd = _date(p.get("birth_date"))
        if bd is None:
            return result(prog, "missing_info", rules, missing=["birth_date"])
        icm_end = end_of_month_after(bd, 12)  # last day of the month of the first birthday
        if REF_DATE > icm_end:
            return result(prog, "not_eligible", rules, f"ICM ends the month of the infant's first birthday ({icm_end}).")
        svc = "MSS or ICM (maternity-cycle boundary in WAC 182-533-0315 not yet read)"
        flags.append("maternity_cycle_unverified")
    else:
        svc = "MSS"
    rules.append(("ah-wa-category-001", "wac-182-505-0115"))
    if ah_res["status"] == "eligible_now" and "already_enrolled" in ah_res["flags"]:
        return result(prog, "eligible_now", rules, f"On Apple Health. Service: {svc}.", flags=flags)
    if ah_res["status"] == "eligible_now":
        return result(prog, "eligible_later", rules, f"Needs Apple Health first; qualifies for it now. Service: {svc}.",
                      starts="after Apple Health enrollment", flags=flags + ["eligibility_chain"])
    if ah_res["status"] == "missing_info":
        return result(prog, "missing_info", rules, "Depends on Apple Health.", missing=ah_res["missing_fields"].split(";"), flags=flags)
    if st == "postpartum":
        return result(prog, "needs_review", rules,
                      "Parent not Apple Health-eligible, but ICM depends on the infant's Apple Health, which uses child limits not in our rules.",
                      flags=flags + ["infant_coverage_not_modeled"])
    return result(prog, "not_eligible", rules, "Requires Apple Health coverage.", flags=flags)


ENROLLED_KEY = {"wic": "wic", "basic_food": "snap"}


def respect_enrollment(p, r):
    """If the client already gets the benefit, show it as current, but keep what our rules said
    so reviewers can spot rules that disagree with real enrollment."""
    key = ENROLLED_KEY.get(r["program"])
    if key and key in _list(p.get("current_benefits")) and r["status"] != "eligible_now":
        r = dict(r)
        r["note"] = f"Already enrolled. Our rules alone would say {r['status']}: {r['note']}"
        r["flags"] = ";".join(x for x in [r["flags"], "already_enrolled", f"rules_say_{r['status']}"] if x)
        r["status"], r["starts"], r["missing_fields"] = "eligible_now", "", ""
    return r


def evaluate(p, scenario="baseline"):
    sc = SCENARIOS[scenario]
    ah = apple_health(p, sc)
    out = [ah, wic(p, sc, ah), basic_food(p, sc), paid_leave(p, sc), first_steps(p, sc, ah)]
    return [respect_enrollment(p, r) for r in out]
