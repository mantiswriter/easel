"""Run 2 PROTOTYPE evaluator: 14 Washington programs (government and nonprofit) plus workflow helpers.

Still Lane D experiment code, not the Lane B engine. Deterministic, no LLM.
Thresholds carry source ids from PR #5 (data/reference/wa_income_limits.json) and
v2/SOURCES_RUN2.md.

Statuses
  eligible_now    hard rules pass today
  eligible_later  passes from a date, or after one step (e.g. "after Apple Health enrollment")
  likely_fit      soft, discretionary or funding-limited criteria look met: contact to confirm
  needs_review    facts known, but our verified rules don't settle it
  missing_info    an unanswered (or "not sure") question blocks the decision
  not_eligible    fails a rule

Workflow helpers
  evaluate(p)          -> list of program results
  borderline flags     income within 5% of a line
  action_plan(p, res)  -> ordered next steps for the navigator
  plan_questions(p)    -> which intake questions to ask (skips ones that can't change any result)
"""
import datetime as dt

REF_DATE = dt.date(2026, 12, 4)
BORDERLINE = 0.05

FPL_ANNUAL_2026 = {1: 15960, 2: 21640, 3: 27320, 4: 33000, 5: 38680, 6: 44360, 7: 50040, 8: 55720}
AH_215 = {1: 2860, 2: 3879, 3: 4896, 4: 5913, 5: 6932, 6: 7949}              # hca-income-standards-2026-04
AH_CHIP_317 = {1: 4216, 2: 5719, 3: 7218, 4: 8718, 5: 10220, 6: 11719}       # same chart, CHIP T2
WIC_185 = {1: 2461, 2: 3337, 3: 4212, 4: 5088, 5: 5964, 6: 6839, 7: 7715}    # doh-wic-eligibility
BF_CE_200 = {1: 2660, 2: 3607, 3: 4553, 4: 5500, 5: 6447, 6: 7393, 7: 8340, 8: 9287, 9: 10233, 10: 11180}
TANF_MAX_EARNED = {1: 1400, 2: 1640, 3: 1912, 4: 2166, 5: 2418, 6: 2680, 7: 3016, 8: 3284, 9: 3558, 10: 3824}
PFML_HOURS = 820

SRC = {
    "wac-182-505-0115": "https://app.leg.wa.gov/wac/default.aspx?cite=182-505-0115",
    "hca-income-standards-2026-04": "https://www.hca.wa.gov/assets/free-or-low-cost/income-standards-20260401.pdf",
    "cfr-7-246-7": "https://www.ecfr.gov/current/title-7/subtitle-B/chapter-II/subchapter-A/part-246/subpart-C/section-246.7",
    "doh-wic-eligibility": "https://doh.wa.gov/you-and-your-family/wic/wic-eligibility",
    "wac-388-414-0001": "https://app.leg.wa.gov/wac/default.aspx?cite=388-414-0001",
    "dshs-eaz-basic-food-ce": "https://www.dshs.wa.gov/book/export/html/823",
    "dshs-hr1-impact-2025": "https://www.dshs.wa.gov/sites/default/files/H.R.1%20Impact%20Infographics%20for%20DSHS%20%2810.21.25%29.pdf",
    "rcw-50a-15-010": "https://app.leg.wa.gov/RCW/default.aspx?cite=50A.15.010",
    "pfml-faq-eligibility": "https://paidleave.wa.gov/question/who-is-eligible-for-paid-family-and-medical-leave-can-part-time-or-seasonal-employees-take-leave/",
    "hca-mss-icm-bg-2026-01": "https://www.hca.wa.gov/assets/billers-and-providers/MSS-ICM-bg-20260101.pdf",
    "wac-388-400-0055": "https://app.leg.wa.gov/wac/default.aspx?cite=388-400-0055",
    "wac-388-478-0035": "https://lawfilesext.leg.wa.gov/law/WAC/WAC%20388%20%20TITLE/WAC%20388%20-478%20%20CHAPTER/WAC%20388%20-478%20-0035.htm",
    "cfr-47-54-409": "https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-54/subpart-E/section-54.409",
    "commerce-liheap": "https://www.commerce.wa.gov/liheap",
    "dcyf-head-start": "https://dcyf.wa.gov/services/earlylearning-childcare/headstart",
    "changent-nfp": "https://changent.org/nfp-moms/",
    "psw-warm-line": "https://perinatalsupport.org/warm-line/",
    "commerce-diaper-program": "https://www.commerce.wa.gov/community-initiatives/wa-diaper-program/",
    "wa-gov-find-food": "https://wa.gov/how-to-guides/get-help-finding-food",
    "doh-family-resources": "https://doh.wa.gov/es/node/8968",
}

PROGRAMS = {  # key: (label, kind)
    "apple_health_pregnancy": ("Apple Health (pregnancy / after-pregnancy)", "government"),
    "apple_health_kids": ("Apple Health for Kids (baby/children)", "government"),
    "wic": ("WIC", "government"),
    "basic_food": ("Basic Food (SNAP)", "government"),
    "paid_family_leave": ("Paid Family & Medical Leave", "government"),
    "first_steps": ("First Steps (MSS / Infant Case Management)", "government"),
    "pregnant_women_assistance": ("Pregnant Women Assistance (cash)", "government"),
    "tanf": ("TANF / WorkFirst (cash)", "government"),
    "lifeline": ("Lifeline phone/internet discount", "government"),
    "liheap": ("LIHEAP energy assistance", "government (funding-limited)"),
    "early_head_start": ("Early Head Start (expectant families, 0-3)", "government (slot-limited)"),
    "nurse_family_partnership": ("Nurse-Family Partnership", "nonprofit"),
    "perinatal_support_wa": ("Perinatal Support Washington (PSI WA)", "nonprofit"),
    "diaper_program": ("WA Diaper Program distributors", "nonprofit (state-funded)"),
}
UNIVERSAL = [
    ("Food banks (Food Lifeline map, Northwest Harvest network)", "wa-gov-find-food"),
    ("WithinReach Family Health Hotline 1-800-322-2588 / ParentHelp123", "doh-family-resources"),
    ("Perinatal Support Washington Warm Line 1-888-404-7763", "psw-warm-line"),
]
NON_CITIZEN_LAWFUL = {"lpr_5yr_plus", "lpr_under_5yr", "refugee_asylee", "other_lawfully_present", "daca"}
UNKNOWN = ("", None, "not_sure", "prefer_not_to_say")


# ------------------------------------------------------------------ helpers
def fpl_m(n):
    return FPL_ANNUAL_2026.get(n, 55720 + 5680 * (n - 8)) / 12


def pct_line(table, pct, n):
    """Chart value if listed, else derived from % FPL (flagged)."""
    if n in table:
        return table[n], []
    return round(fpl_m(n) * pct / 100), [f"derived_{pct}pct_hh{n}"]


def d(v):
    return None if v in UNKNOWN else dt.date.fromisoformat(v)


def i(v):
    return None if v in UNKNOWN else int(v)


def lst(v):
    return [x for x in (v or "").split(";") if x]


def eom_after(day, months):
    y, m = day.year, day.month + months
    y += (m - 1) // 12
    m = (m - 1) % 12 + 1
    return dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)


def add_years(day, n):
    try:
        return day.replace(year=day.year + n)
    except ValueError:
        return day.replace(year=day.year + n, day=28)


def R(prog, status, rules, note="", starts="", missing=(), flags=()):
    return {"program": prog, "label": PROGRAMS[prog][0], "kind": PROGRAMS[prog][1], "status": status,
            "starts": starts, "missing_fields": ";".join(dict.fromkeys(missing)),
            "rule_ids": ";".join(r[0] for r in rules), "source_ids": ";".join(dict.fromkeys(r[1] for r in rules)),
            "note": note, "flags": ";".join(dict.fromkeys(f for f in flags if f))}


def border(inc, lim):
    return "borderline_income" if inc is not None and lim and abs(inc - lim) <= BORDERLINE * lim else ""


class Ctx:
    """Derived facts used by every program. Each program picks the household size it needs."""

    def __init__(self, p):
        self.p = p
        self.st = p.get("pregnancy_status") or "not_sure"
        self.due, self.birth, self.ended = d(p.get("due_date")), d(p.get("birth_date")), d(p.get("pregnancy_end_date"))
        self.kids = None if p.get("children_ages") == "not_sure" else [int(k) for k in lst(p.get("children_ages"))]
        self.adults = i(p.get("adults_in_household"))
        eb = p.get("expected_babies")
        self.babies = 1 if eb in UNKNOWN else int(eb)
        self.babies_flag = "expected_babies_assumed_1" if self.st == "pregnant" and eb in UNKNOWN else ""
        self.earned, self.other = i(p.get("income_earned_monthly")), i(p.get("income_other_monthly"))
        self.income = None if self.earned is None else self.earned + (self.other or 0)
        self.ben = set(lst(p.get("current_benefits")))
        self.on_medicaid = p.get("insurance") == "medicaid" or "medicaid" in self.ben
        self.imm = p.get("immigration_status") or ""
        self.age = i(p.get("age"))
        self.rf = set(lst(p.get("risk_factors")))
        self.weeks = None
        if self.st == "pregnant" and self.due:
            self.weeks = 40 - (self.due - REF_DATE).days // 7
        # infant = born in last 12 months (postpartum) ; young children from ages list
        self.infant_days = (REF_DATE - self.birth).days if self.st == "postpartum" and self.birth else None

    def hh_born(self):
        if self.adults is None or self.kids is None:
            return None
        return self.adults + len(self.kids)

    def hh_with_unborn(self):
        h = self.hh_born()
        return None if h is None else h + (self.babies if self.st == "pregnant" else 0)

    def has_child_under(self, years):
        if self.st == "postpartum" and self.infant_days is not None and self.infant_days < 365 * years:
            return True
        if self.kids is None:
            return None
        return any(k < years for k in self.kids)

    def pregnancy_end(self):
        return self.birth if self.st == "postpartum" else self.ended if self.st == "pregnancy_ended_no_birth" else None


def income_missing(c, hh):
    return [f for f, v in (("income", c.income), ("household (adults / children_ages)", hh)) if v is None]


# ------------------------------------------------------------------ programs
def apple_health_pregnancy(c):
    k = "apple_health_pregnancy"
    rules = [("ah-wa-category-001", "wac-182-505-0115")]
    fl = ["minor_household_rules_unclear"] if c.age is not None and c.age < 18 else []
    if c.st == "not_sure":
        return R(k, "missing_info", rules, missing=["pregnancy_status"])
    if c.st == "not_pregnant":
        return R(k, "not_eligible", rules, "No current or recent pregnancy.")
    if c.st in ("postpartum", "pregnancy_ended_no_birth"):
        end = c.pregnancy_end()
        if end is None:
            return R(k, "missing_info", rules, missing=["birth_date" if c.st == "postpartum" else "pregnancy_end_date"])
        wend = eom_after(end, 12)
        if REF_DATE > wend:
            return R(k, "not_eligible", rules, f"12-month after-pregnancy period ended {wend}.")
        if c.on_medicaid:
            return R(k, "eligible_now", rules, f"Already enrolled; covered through {wend}.", flags=fl + ["already_enrolled"])
    elif c.on_medicaid:
        return R(k, "eligible_now", rules, "Already enrolled.", flags=fl + ["already_enrolled"])
    hh = c.hh_with_unborn()
    if hh is None and c.income is not None:  # skip household if income passes even for the smallest household
        hh = 2 if c.st in ("pregnant", "postpartum") else 1
        if c.income > AH_215[hh]:
            hh = None
        else:
            fl.append("household_not_needed")
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss, flags=fl)
    lim, lf = pct_line(AH_215, 215, hh)
    rules += [("ah-wa-income-001", "hca-income-standards-2026-04"), ("ah-wa-immigration-001", "wac-182-505-0115")]
    if c.income <= lim:
        note = f"Income ${c.income} <= ${lim} for {hh} (unborn counted). Immigration status not required."
        if c.st == "pregnancy_ended_no_birth":
            note += " After-pregnancy coverage applies after a pregnancy loss too."
        return R(k, "eligible_now", rules, note, flags=fl + lf + [border(c.income, lim), c.babies_flag])
    return R(k, "not_eligible", rules, f"Income ${c.income} > ${lim} for {hh}.", flags=fl + lf + [border(c.income, lim)])


def apple_health_kids(c):
    k = "apple_health_kids"
    rules = [("ahk-wa-income-001", "hca-income-standards-2026-04")]
    has_kid = c.st == "postpartum" or (c.kids and any(a < 19 for a in c.kids))
    if c.st == "not_sure" and not c.kids:
        return R(k, "missing_info", rules, missing=["pregnancy_status"])
    if not has_kid and c.st != "pregnant":
        if c.kids is None:
            return R(k, "missing_info", rules, missing=["children_ages"])
        return R(k, "not_eligible", rules, "No children under 19 recorded.")
    if c.st == "postpartum" and c.p.get("infant_insurance") == "medicaid":
        return R(k, "eligible_now", rules, "Baby already on Apple Health.", flags=["already_enrolled"])
    hh = c.hh_born() if c.st != "pregnant" else c.hh_with_unborn()
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss)
    free, _ = pct_line(AH_215, 215, hh)
    chip, lf = pct_line(AH_CHIP_317, 317, hh)
    who = "baby (from birth)" if c.st == "pregnant" and not has_kid else "children"
    if c.income <= chip:
        tier = "no premium" if c.income <= free else "CHIP, $20-30/month premium"
        note = f"Income ${c.income} vs ${free} (free) / ${chip} (CHIP) for {hh}: {tier}. Covers {who}."
        fl = lf + [border(c.income, free), border(c.income, chip)]
        if c.st == "pregnant" and not has_kid:
            return R(k, "eligible_later", rules, note, starts=c.due.isoformat() if c.due else "at birth", flags=fl)
        return R(k, "eligible_now", rules, note, flags=fl)
    return R(k, "not_eligible", rules, f"Income ${c.income} > CHIP ${chip} for {hh}.", flags=lf + [border(c.income, chip)])


def wic(c, ah):
    k = "wic"
    rules = [("wic-category-001", "cfr-7-246-7")]
    fl = ["already_enrolled"] if "wic" in c.ben else []
    who = None
    if c.st == "pregnant":
        who = "pregnant applicant"
    elif c.st in ("postpartum", "pregnancy_ended_no_birth"):
        end = c.pregnancy_end()
        if end is None:
            return R(k, "missing_info", rules, missing=["birth_date" if c.st == "postpartum" else "pregnancy_end_date"])
        months = (REF_DATE - end).days / 30.44
        bf = c.p.get("breastfeeding")
        if months < 6:
            who = "parent (postpartum <6 mo)"
        elif c.st == "postpartum" and months < 12 and bf == "yes":
            who = "breastfeeding parent"
        elif c.st == "postpartum" and months < 12 and bf in UNKNOWN:
            fl.append("breastfeeding_unknown")
        fl.append("categorical_windows_not_verified")
    u5 = c.has_child_under(5)
    if u5:
        who = (who + " and " if who else "") + "child(ren) under 5"
    if who is None:
        if u5 is None:
            return R(k, "missing_info", rules, missing=["children_ages"] + (["pregnancy_status"] if c.st == "not_sure" else []))
        if c.st == "not_sure":
            return R(k, "missing_info", rules, missing=["pregnancy_status"])
        return R(k, "not_eligible", rules, "No pregnant, postpartum, infant or under-5 household member.", flags=fl)
    adj = [b for b in ("snap", "tanf", "medicaid") if b in c.ben] or (["medicaid"] if c.on_medicaid else [])
    if adj:
        rules.append(("wic-adjunctive-001", "cfr-7-246-7"))
        return R(k, "eligible_now", rules, f"Adjunctively income-eligible via {', '.join(adj)}. Covers: {who}.", flags=fl)
    hh = c.hh_with_unborn()
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, f"Covers: {who}.", missing=miss, flags=fl)
    lim, lf = pct_line(WIC_185, 185, hh)
    rules.append(("wic-wa-income-001", "doh-wic-eligibility"))
    if c.income <= lim:
        return R(k, "eligible_now", rules, f"Income ${c.income} <= ${lim} for {hh}. Covers: {who}.", flags=fl + lf + [border(c.income, lim)])
    if ah["status"] == "eligible_now":
        rules.append(("wic-adjunctive-001", "cfr-7-246-7"))
        return R(k, "eligible_later", rules, f"Over WIC ${lim}, but Apple Health-eligible; enrolling makes WIC income-eligible. Covers: {who}.",
                 starts="after Apple Health enrollment", flags=fl + lf + ["eligibility_chain", border(c.income, lim)])
    return R(k, "not_eligible", rules, f"Income ${c.income} > ${lim} for {hh}.", flags=fl + lf + [border(c.income, lim)])


def immigration_gate(c, k, rules, income_ok, income_note, fl, has_kids):
    """Shared immigration handling for SNAP/cash programs. Returns a result or None to continue."""
    if c.imm in UNKNOWN:
        return R(k, "missing_info", rules, "Optional question. Citizen children can still be screened.", missing=["immigration_status"], flags=fl)
    if c.imm == "undocumented":
        if has_kids and income_ok:
            return R(k, "needs_review", rules, "Applicant ineligible; citizen children may qualify (mixed-status). " + income_note,
                     flags=fl + ["mixed_status_household"])
        return R(k, "not_eligible", rules, "Applicant ineligible on immigration status. " + income_note, flags=fl)
    if c.imm in NON_CITIZEN_LAWFUL and income_ok:
        return R(k, "needs_review", rules, f"Income passes; non-citizen ({c.imm}) rules changed under H.R.1 and are unverified. " + income_note,
                 flags=fl + ["hr1_unverified"])
    return None


def basic_food(c):
    k = "basic_food"
    rules = [("bf-wa-ce-001", "wac-388-414-0001"), ("bf-wa-ce-002", "dshs-eaz-basic-food-ce")]
    fl = ["already_enrolled"] if "snap" in c.ben else []
    hh = c.hh_born()  # SNAP never counts the unborn child
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss + (["immigration_status"] if c.imm in UNKNOWN else []), flags=fl)
    lim, lf = pct_line(BF_CE_200, 200, hh)
    ok = c.income <= lim
    note = f"Income ${c.income} {'<=' if ok else '>'} ${lim} for SNAP household of {hh} (unborn not counted)."
    has_kids = bool(c.kids) or c.st == "postpartum"
    fl += lf + [border(c.income, lim)]
    rules.append(("bf-immigration-001", "dshs-hr1-impact-2025"))
    g = immigration_gate(c, k, rules, ok, note, fl, has_kids)
    if g:
        return g
    return R(k, "eligible_now" if ok else "not_eligible", rules, note, flags=fl)


def paid_leave(c):
    k = "paid_family_leave"
    rules = [("pfml-wa-hours-001", "rcw-50a-15-010")]
    fl = ["qualifying_period_approximated"]
    if c.st == "not_sure":
        return R(k, "missing_info", rules, missing=["pregnancy_status"], flags=fl)
    if c.st in ("not_pregnant", "pregnancy_ended_no_birth"):
        note = "No birth/bonding event." + (" Medical leave for recovery may apply; not modeled." if c.st == "pregnancy_ended_no_birth" else "")
        return R(k, "not_eligible", rules, note, flags=fl)
    if c.st == "postpartum":
        if c.birth is None:
            return R(k, "missing_info", rules, missing=["birth_date"], flags=fl)
        if REF_DATE > add_years(c.birth, 1):
            return R(k, "not_eligible", rules, f"Bonding window closed {add_years(c.birth, 1)}.", flags=fl)
    emp = c.p.get("employment")
    if emp == "self_employed":
        opt = c.p.get("pfml_self_employed_opt_in")
        if opt in UNKNOWN:
            return R(k, "missing_info", rules, "Self-employed: covered only if opted in.", missing=["pfml_self_employed_opt_in"], flags=fl)
        if opt == "no":
            return R(k, "not_eligible", rules, "Self-employed and not opted in.", flags=fl + ["opt_in_rule_not_verified"])
        fl.append("opt_in_rule_not_verified")
    hrs = i(c.p.get("hours_worked_last_12mo"))
    if hrs is None:
        return R(k, "missing_info", rules, missing=["hours_worked_last_12mo"], flags=fl)
    rules.append(("pfml-wa-hours-faq-001", "pfml-faq-eligibility"))
    if hrs >= PFML_HOURS:
        if c.st == "pregnant":
            return R(k, "eligible_later", rules, f"{hrs} h >= 820. Bonding leave from birth; medical leave may start sooner.",
                     starts=c.due.isoformat() if c.due else "at birth", flags=fl)
        return R(k, "eligible_now", rules, f"{hrs} h >= 820. Bonding leave until {add_years(c.birth, 1)}.", flags=fl)
    hw = i(c.p.get("hours_per_week")) or 0
    if c.st == "pregnant" and hw and emp != "not_working" and c.due:
        need = -(-(PFML_HOURS - hrs) // hw)
        reach = REF_DATE + dt.timedelta(weeks=need)
        if (i(c.p.get("weeks_worked_last_12mo")) or 0) + need <= 52 and reach <= add_years(c.due, 1):
            return R(k, "eligible_later", rules, f"{hrs} h now; reaches 820 around {reach} at {hw} h/wk.",
                     starts=max(reach, c.due).isoformat(), flags=fl + ["projected_hours"])
    return R(k, "not_eligible", rules, f"{hrs} h < 820.", flags=fl)


def first_steps(c, ah, ahk):
    k = "first_steps"
    rules = [("fs-mss-icm-001", "hca-mss-icm-bg-2026-01")]
    if c.st == "not_sure":
        return R(k, "missing_info", rules, missing=["pregnancy_status"])
    if c.st in ("not_pregnant", "pregnancy_ended_no_birth"):
        return R(k, "not_eligible", rules, "MSS needs a pregnancy (maternity cycle); ICM needs an infant.",
                 flags=["maternity_cycle_unverified"] if c.st == "pregnancy_ended_no_birth" else [])
    fl = []
    if c.st == "postpartum":
        if c.birth is None:
            return R(k, "missing_info", rules, missing=["birth_date"])
        if REF_DATE > eom_after(c.birth, 12):
            return R(k, "not_eligible", rules, "ICM ends the month of the first birthday.")
        fl.append("maternity_cycle_unverified")
    rules.append(("ah-wa-category-001", "wac-182-505-0115"))
    if ah["status"] == "eligible_now" and "already_enrolled" in ah["flags"]:
        return R(k, "eligible_now", rules, "On Apple Health.", flags=fl)
    if ah["status"] == "eligible_now":
        return R(k, "eligible_later", rules, "Qualifies for Apple Health now; First Steps follows enrollment.",
                 starts="after Apple Health enrollment", flags=fl + ["eligibility_chain"])
    if c.st == "postpartum" and ahk["status"] == "eligible_now":  # ICM: infant's Apple Health is what counts
        st = "eligible_now" if "already_enrolled" in ahk["flags"] else "eligible_later"
        return R(k, st, rules + [("ahk-wa-income-001", "hca-income-standards-2026-04")],
                 "Infant Case Management via the baby's Apple Health.", starts="" if st == "eligible_now" else "after baby's Apple Health enrollment",
                 flags=fl + (["eligibility_chain"] if st != "eligible_now" else []))
    if ah["status"] == "missing_info":
        return R(k, "missing_info", rules, "Depends on Apple Health.", missing=ah["missing_fields"].split(";"), flags=fl)
    return R(k, "not_eligible", rules, "Requires Apple Health (parent or infant).", flags=fl)


def cash_assistance(c, k):
    """PWA (pregnant, no children) and TANF (family with children). Earned-income screen only."""
    rules = [("cash-wa-earned-001", "wac-388-478-0035")]
    if k == "pregnant_women_assistance":
        rules.insert(0, ("pwa-wa-category-001", "wac-388-400-0055"))
        if c.st == "not_sure":
            return R(k, "missing_info", rules, missing=["pregnancy_status"])
        if c.st != "pregnant":
            return R(k, "not_eligible", rules, "PWA is for pregnant people.")
        if c.kids is None:
            return R(k, "missing_info", rules, missing=["children_ages"])
        if c.kids:
            return R(k, "not_eligible", rules, "Has children, so TANF (not PWA) is the program to check.")
        au = min(c.adults or 1, 2)
        fl = ["assistance_unit_size_assumed", "resources_and_unearned_income_not_tested"]
        if c.age is not None and c.age < 18:
            fl.append("minor_household_rules_unclear")
    else:
        rules.insert(0, ("tanf-wa-category-001", "wac-388-400-0055"))  # cited via PWA's TANF reference
        has_kids = bool(c.kids) or c.st == "postpartum"
        if c.kids is None and c.st != "postpartum":
            return R(k, "missing_info", rules, missing=["children_ages"])
        if not has_kids:
            return R(k, "not_eligible", rules, "TANF needs a child in the household (pregnant with no children: see PWA).",
                     flags=["tanf_category_rule_not_verified"])
        au = c.hh_born()
        fl = ["tanf_category_rule_not_verified", "resources_and_unearned_income_not_tested"]
        if "tanf" in c.ben:
            return R(k, "eligible_now", rules, "Already receiving TANF.", flags=fl + ["already_enrolled"])
    if c.earned is None or au is None:
        return R(k, "missing_info", rules, missing=income_missing(c, au), flags=fl)
    lim, lf = (TANF_MAX_EARNED.get(au, TANF_MAX_EARNED[10]), [])
    ok = c.earned <= lim
    note = f"Earned ${c.earned} {'<=' if ok else '>'} max earned ${lim} for {au}."
    fl += lf + [border(c.earned, lim)]
    g = immigration_gate(c, k, rules, ok, note, fl, bool(c.kids) or c.st == "postpartum")
    if g:
        return g
    if not ok:
        return R(k, "not_eligible", rules, note, flags=fl)
    if k == "tanf":
        return R(k, "likely_fit", rules, note + " Earned-income screen passes; DSHS decides (category rules unverified).", flags=fl)
    return R(k, "eligible_now", rules, note + " Resources and unearned income not checked.", flags=fl)


def lifeline(c, ah, bf):
    k = "lifeline"
    rules = [("lifeline-001", "cfr-47-54-409")]
    via = [b for b in ("medicaid", "snap", "ssi", "public_housing") if b in c.ben] or (["medicaid"] if c.on_medicaid else [])
    if via:
        return R(k, "eligible_now", rules, f"Qualifies through {', '.join(via)}. One discount per household.")
    hh = c.hh_born()
    if c.income is not None and hh is not None:
        lim = round(fpl_m(hh) * 1.35)
        if c.income <= lim:
            return R(k, "eligible_now", rules, f"Income ${c.income} <= 135% FPL ${lim} for {hh}.",
                     flags=["derived_135pct", border(c.income, lim)])
    if ah["status"] == "eligible_now" or bf["status"] == "eligible_now":
        return R(k, "eligible_later", rules, "Qualifies once enrolled in Apple Health or Basic Food.",
                 starts="after Apple Health / Basic Food enrollment", flags=["eligibility_chain"])
    if c.income is None or hh is None:
        return R(k, "missing_info", rules, missing=income_missing(c, hh))
    return R(k, "not_eligible", rules, f"Income over 135% FPL and no qualifying program.", flags=["derived_135pct"])


def liheap(c):
    k = "liheap"
    rules = [("liheap-wa-001", "commerce-liheap")]
    hh = c.hh_born()
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss)
    lim = round(fpl_m(hh) * 1.5)
    if c.income <= lim:
        note = f"Income ${c.income} <= 150% FPL ${lim} for {hh} (program uses net income; we have gross). Local agency decides; funding-limited."
        if c.p.get("housing_status") == "homeless":
            note += " Needs a home energy bill; may not apply while homeless."
        return R(k, "likely_fit", rules, note, flags=["derived_150pct", border(c.income, lim)])
    return R(k, "not_eligible", rules, f"Gross ${c.income} > ${lim}; net income might still qualify.",
             flags=["derived_150pct", "gross_vs_net", border(c.income, lim)])


def early_head_start(c):
    k = "early_head_start"
    rules = [("ehs-001", "dcyf-head-start")]
    u3 = c.has_child_under(3)
    if c.st != "pregnant" and not u3:
        if u3 is None:
            return R(k, "missing_info", rules, missing=["children_ages"])
        return R(k, "not_eligible", rules, "Serves expectant families and children under 3.")
    cat = [b for b in ("tanf", "ssi", "snap") if b in c.ben] + (["homeless"] if c.p.get("housing_status") == "homeless" else [])
    if cat:
        return R(k, "likely_fit", rules, f"Categorically eligible via {', '.join(cat)}. Enrollment depends on local slots.", flags=["slot_limited"])
    hh = c.hh_with_unborn()
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss)
    p100, p130 = round(fpl_m(hh)), round(fpl_m(hh) * 1.3)
    fl = ["slot_limited", "derived_fpl", "household_counting_unverified"]
    if c.income <= p100:
        return R(k, "likely_fit", rules, f"Income ${c.income} <= 100% FPL ${p100} (priority). Contact local program.", flags=fl + [border(c.income, p100)])
    if c.income <= p130:
        return R(k, "likely_fit", rules, f"Income ${c.income} within 130% FPL ${p130} (lower priority).", flags=fl + [border(c.income, p130), "lower_priority"])
    return R(k, "not_eligible", rules, f"Income ${c.income} > 130% FPL ${p130}.", flags=fl + [border(c.income, p130)])


def nfp(c, ah):
    k = "nurse_family_partnership"
    rules = [("nfp-001", "changent-nfp")]
    if c.st == "not_sure":
        return R(k, "missing_info", rules, missing=["pregnancy_status"])
    if c.st != "pregnant":
        return R(k, "not_eligible", rules, "Enrolls first-time pregnant people by 28 weeks.")
    if c.p.get("first_pregnancy") != "TRUE":
        if c.p.get("first_pregnancy") in UNKNOWN:
            return R(k, "missing_info", rules, missing=["first_pregnancy"])
        return R(k, "not_eligible", rules, "Not a first baby.")
    if c.weeks is None:
        return R(k, "missing_info", rules, missing=["due_date"])
    if c.weeks > 28:
        return R(k, "not_eligible", rules, f"{c.weeks} weeks pregnant; NFP enrolls by 28 weeks.")
    if ah["status"] == "eligible_now":
        return R(k, "likely_fit", rules, f"First baby, {c.weeks} weeks. Income likely within NFP limits (Apple Health-eligible). Availability varies by county.",
                 flags=["income_line_unpublished", "local_availability"])
    if ah["status"] == "missing_info":
        return R(k, "missing_info", rules, missing=ah["missing_fields"].split(";"))
    return R(k, "needs_review", rules, "First baby within 28 weeks, but over Apple Health income; NFP's income line is unpublished.",
             flags=["income_line_unpublished"])


def perinatal_support(c):
    k = "perinatal_support_wa"
    rules = [("psw-001", "psw-warm-line")]
    signals = [s for s in ("perinatal_mental_health", "substance_use", "intimate_partner_violence") if s in c.rf]
    if c.st == "pregnancy_ended_no_birth":
        signals.append("pregnancy_loss")
    if c.st in ("pregnant", "postpartum", "pregnancy_ended_no_birth") or c.has_child_under(1):
        if signals:
            return R(k, "likely_fit", rules, f"Free warm line and groups for all parents; recommended given {', '.join(signals)}.", flags=["priority_referral"])
        return R(k, "likely_fit", rules, "Free warm line and groups for all parents; no eligibility limits.")
    return R(k, "not_eligible", rules, "Serves parents in the perinatal period.")


def diapers(c):
    k = "diaper_program"
    rules = [("diaper-001", "commerce-diaper-program")]
    u3 = c.has_child_under(3)
    need = c.income is not None and c.hh_born() is not None and c.income <= fpl_m(c.hh_born()) * 2 or bool(c.ben & {"snap", "wic", "medicaid", "tanf"})
    fl = ["no_published_criteria"]
    if u3 or c.st == "pregnant":
        if not need and c.income is None:
            return R(k, "missing_info", rules, missing=["income"], flags=fl)
        if need:
            if u3:
                return R(k, "likely_fit", rules, "Family with a child under 3 and low income or benefits. Contact a funded distributor.", flags=fl)
            return R(k, "likely_fit", rules, "Diapers from birth. Contact a funded distributor before the due date.",
                     starts=c.due.isoformat() if c.due else "at birth", flags=fl)
        return R(k, "not_eligible", rules, "Distributors prioritize low-income families; income above 200% FPL.", flags=fl + ["soft_cutoff_assumed"])
    if u3 is None:
        return R(k, "missing_info", rules, missing=["children_ages"], flags=fl)
    return R(k, "not_eligible", rules, "No child in diapers expected.", flags=fl)


def evaluate(p):
    c = Ctx(p)
    ah = apple_health_pregnancy(c)
    ahk = apple_health_kids(c)
    bf = basic_food(c)
    out = [ah, ahk, wic(c, ah), bf, paid_leave(c), first_steps(c, ah, ahk),
           cash_assistance(c, "pregnant_women_assistance"), cash_assistance(c, "tanf"),
           lifeline(c, ah, bf), liheap(c), early_head_start(c), nfp(c, ah), perinatal_support(c), diapers(c)]
    for r in out:  # already enrolled wins over rules, but keep the rule verdict visible
        key = {"wic": "wic", "basic_food": "snap"}.get(r["program"])
        if key and key in c.ben and r["status"] != "eligible_now":
            r["note"] = f"Already enrolled. Rules alone: {r['status']}. {r['note']}"
            r["flags"] = ";".join(x for x in [r["flags"], "already_enrolled", f"rules_say_{r['status']}"] if x)
            r["status"], r["starts"], r["missing_fields"] = "eligible_now", "", ""
    return out


# ------------------------------------------------------------------ workflow
QUESTION_ORDER = [  # (field, ask_if, candidate values used to test whether the answer could change anything)
    ("pregnancy_status", None, None),
    ("due_date", lambda p: p.get("pregnancy_status") == "pregnant", None),
    ("birth_date", lambda p: p.get("pregnancy_status") == "postpartum", None),
    ("pregnancy_end_date", lambda p: p.get("pregnancy_status") == "pregnancy_ended_no_birth", None),
    ("adults_in_household", None, None),
    ("children_ages", None, None),
    ("expected_babies", lambda p: p.get("pregnancy_status") == "pregnant", ["1", "2"]),
    ("income_earned_monthly", None, None),
    ("income_other_monthly", None, None),
    ("current_benefits", None, ["", "medicaid;snap;wic;tanf;ssi"]),
    ("insurance", None, ["none", "medicaid", "private"]),
    ("infant_insurance", lambda p: p.get("pregnancy_status") == "postpartum", ["none", "medicaid"]),
    ("employment", None, None),
    ("hours_worked_last_12mo", None, ["0", "2080"]),
    ("pfml_self_employed_opt_in", lambda p: p.get("employment") == "self_employed", ["yes", "no"]),
    ("breastfeeding", lambda p: p.get("pregnancy_status") == "postpartum", ["yes", "no"]),
    ("first_pregnancy", None, ["TRUE", "FALSE"]),
    ("age", None, ["16", "30"]),
    ("minor_lives_with_parents", lambda p: (i(p.get("age")) or 99) < 18, None),
    ("housing_status", None, ["stable", "homeless"]),
    ("risk_factors", None, ["", "perinatal_mental_health"]),
    ("immigration_status", None, ["us_citizen", "lpr_under_5yr", "undocumented"]),  # asked last, optional
]
FIT_PREFS = ["language", "transport", "religion", "lgbtq_affirming", "diet", "safety"]


def statuses(p):
    return tuple(r["status"] for r in evaluate(p))


def outcome(p):
    """Status plus what is still missing: an answer matters if it changes either."""
    return tuple((r["status"], r["missing_fields"]) for r in evaluate(p))


def plan_questions(p, oracle=False):
    """Walk QUESTION_ORDER the way a navigator would. Core questions (no candidate list) are always
    asked when their condition holds. A question with candidate values is asked only if some candidate
    answer would change at least one program result, given ONLY the answers collected so far (later
    questions still unknown). With oracle=True the later answers are assumed known, which gives an
    upper bound on how much skipping is possible. Returns (asked, skipped)."""
    fields = [q[0] for q in QUESTION_ORDER]
    asked, skipped = [], []
    for n, (field, cond, cands) in enumerate(QUESTION_ORDER):
        if cond is not None and not cond(p):
            skipped.append(field)
            continue
        if cands is None:
            asked.append(field)
            continue
        base = dict(p) if oracle else {**p, **{f: "" for f in fields[n + 1:]}}
        outs = {outcome({**base, field: v}) for v in cands}
        (asked if len(outs) > 1 else skipped).append(field)
    return asked, skipped


def next_questions(results):
    cnt = {}
    for r in results:
        for f in lst(r["missing_fields"]):
            cnt[f] = cnt.get(f, 0) + 1
    return sorted(cnt.items(), key=lambda x: -x[1])


def action_plan(p, results):
    by = {r["program"]: r for r in results}
    steps = []
    chain = [r["label"] for r in results if "after Apple Health" in r["starts"]]
    if by["apple_health_pregnancy"]["status"] == "eligible_now" and "already_enrolled" not in by["apple_health_pregnancy"]["flags"]:
        steps.append("1. Apply for Apple Health now" + (f" - this also unlocks: {', '.join(chain)}" if chain else ""))
    now = [r["label"] for r in results if r["status"] == "eligible_now" and "already_enrolled" not in r["flags"]
           and r["program"] != "apple_health_pregnancy"]
    if now:
        steps.append(f"{len(steps) + 1}. Apply now: {', '.join(now)}")
    later = [f"{r['label']} ({r['starts']})" for r in results if r["status"] == "eligible_later" and "after Apple Health" not in r["starts"]]
    if later:
        steps.append(f"{len(steps) + 1}. Plan ahead: {', '.join(later)}")
    soft = [r["label"] + (" [priority]" if "priority_referral" in r["flags"] else "") for r in results if r["status"] == "likely_fit"]
    if soft:
        steps.append(f"{len(steps) + 1}. Contact to confirm: {', '.join(soft)}")
    rev = [r["label"] for r in results if r["status"] == "needs_review"]
    if rev:
        steps.append(f"{len(steps) + 1}. Ask a specialist: {', '.join(rev)}")
    q = next_questions(results)
    if q:
        steps.append(f"{len(steps) + 1}. Ask next: " + ", ".join(f"{f} (unblocks {n})" for f, n in q[:3]))
    bl = sorted({r["label"] for r in results if "borderline_income" in r["flags"]})
    if bl:
        steps.append(f"{len(steps) + 1}. Double-check income: close to the line for {', '.join(bl)}")
    steps.append(f"{len(steps) + 1}. Share with everyone: " + "; ".join(u[0] for u in UNIVERSAL))
    return steps
