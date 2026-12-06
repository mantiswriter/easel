"""Run 3 PROTOTYPE evaluator: 18 Washington programs plus a needs layer, follow-up schedule and top-3 plan.

Built from engine_v2.py (run 2). Changes are listed in v3/README.md.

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
# hca-fpo: "at or below 260 percent of the federal poverty level"; HCA's monthly table, household 1-8,
# "Income amounts effective April 1, 2026 through March 31, 2027" (hca-fpo-brochure-2026-04).
FPO_260 = {1: 3525, 2: 4781, 3: 6034, 4: 7288, 5: 8544, 6: 9797, 7: 11051, 8: 12307}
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
    "dcyf-wccc": "https://dcyf.wa.gov/services/earlylearning-childcare/getting-help/wccc",
    "dcyf-wccc-copay-2026": "https://www.dcyf.wa.gov/sites/default/files/pdf/copay_calculation_table.pdf",
    "wac-182-546-5300": "https://lawfilesext.leg.wa.gov/Law/WAC/WAC%20182%20%20TITLE/WAC%20182%20-546%20%20CHAPTER/WAC%20182%20-546%20-5300.htm",
    "hca-nemt": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/transportation-services-nonemergency",
    "headstart-homeless-faq": "https://www.headstart.gov/family-support-well-being/article/faqs-about-serving-families-experiencing-homelessness",
    "commerce-coordinated-entry": "https://www.commerce.wa.gov/?p=74544",
    "wa-gov-housing": "https://wa.gov/how-to-guides/housing-assistance",
    "doh-cyshcn": "https://www.doh.wa.gov/CYSHCN",
    "wac-182-532-510": "https://app.leg.wa.gov/wac/default.aspx?cite=182-532-510",
    "hca-fpo": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/family-planning-only",
    "hca-fpo-brochure-2026-04": "https://www.hca.wa.gov/assets/free-or-low-cost/13-0073-family-planning-only-coverage.pdf",
    "hca-fpo-noncitizen": "https://www.hca.wa.gov/assets/free-or-low-cost/13-0058.pdf",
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
    "working_connections_child_care": ("Working Connections Child Care", "government"),
    "apple_health_rides": ("Apple Health rides to medical appointments (NEMT)", "government"),
    "housing_coordinated_entry": ("Housing help: county coordinated entry", "government (waitlist)"),
    "cyshcn": ("Children with Special Health Care Needs coordinators", "government"),
    "family_planning_only": ("Apple Health Family Planning Only (birth control coverage)", "government"),
}
UNIVERSAL = [
    ("Food banks (Food Lifeline map, Northwest Harvest network)", "wa-gov-find-food"),
    ("WithinReach Family Health Hotline 1-800-322-2588 / ParentHelp123", "doh-family-resources"),
    ("Perinatal Support Washington Warm Line 1-888-404-7763", "psw-warm-line"),
]
NON_CITIZEN_LAWFUL = {"lpr_5yr_plus", "lpr_under_5yr", "refugee_asylee", "other_lawfully_present", "daca"}
UNKNOWN = ("", None, "not_sure", "prefer_not_to_say", "declined")
# McKinney-Vento "lacks a fixed, regular, and adequate nighttime residence", incl. doubled up (headstart.gov FAQ)
HOMELESS = {"doubled_up", "shelter", "no_steady_place", "hotel_motel"}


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
        # pregnancy_end_date was dropped from intake (2026-12-05): the status question already says "in the last year".
        self.due, self.birth = d(p.get("due_date")), d(p.get("birth_date"))
        self.kids = None if p.get("children_ages") == "not_sure" else [int(k) for k in lst(p.get("children_ages"))]
        self.adults = i(p.get("adults_in_household"))
        eb = p.get("expected_babies")
        self.babies = 1 if eb in UNKNOWN else int(eb)
        self.babies_flag = "expected_babies_assumed_1" if self.st == "pregnant" and eb in UNKNOWN else ""
        # One income field (2026-12-05): total household income before tax, USD/month. Earned and other income are
        # no longer asked apart, so cash programs' earned-income test uses the total (see cash_assistance).
        self.income = i(p.get("household_income_monthly"))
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
        return self.birth if self.st == "postpartum" else None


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
    if c.st == "pregnancy_ended_no_birth":
        # No end date is asked; the status question covers the last year, inside the 12-month window.
        fl.append("pregnancy_end_within_year_assumed")
        if c.on_medicaid:
            return R(k, "eligible_now", rules, "Already enrolled; covered for 12 months after the pregnancy ended.",
                     flags=fl + ["already_enrolled"])
    elif c.st == "postpartum":
        end = c.pregnancy_end()
        if end is None:
            return R(k, "missing_info", rules, missing=["birth_date"])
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
    elif c.st == "pregnancy_ended_no_birth":
        # WIC covers 6 months after a pregnancy ends; no end date is asked, so a person checks the date.
        who = "parent (pregnancy ended; WIC covers 6 months after, check the date)"
        fl.append("pregnancy_end_date_not_asked")
    elif c.st == "postpartum":
        end = c.pregnancy_end()
        if end is None:
            return R(k, "missing_info", rules, missing=["birth_date"])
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
    # Hours worked and the self-employed opt-in were dropped from intake (2026-12-05), so the 820-hour test
    # can't be run here: working clients are sent to check it, never ruled in or out on a guess.
    emp = c.p.get("employment")
    rules.append(("pfml-wa-hours-faq-001", "pfml-faq-eligibility"))
    fl.append("hours_not_asked")
    if emp in UNKNOWN or emp is None:
        return R(k, "missing_info", rules, missing=["employment"], flags=fl)
    if emp in ("not_working", "in_school", "student"):
        return R(k, "not_eligible", rules, "Not working now; Paid Leave needs 820 hours of work in Washington in the past year. "
                 "Recheck if they worked earlier in the year.", flags=fl)
    when = "from the birth" if c.st == "pregnant" else f"until {add_years(c.birth, 1)}"
    note = (f"Bonding leave {when} if they worked 820+ hours in Washington in the past year "
            "(full time for about 5 months). Check hours at paidleave.wa.gov.")
    if emp == "self_employed":
        note = "Self-employed: covered only if they opted in to Paid Leave. " + note
        fl.append("opt_in_rule_not_verified")
    return R(k, "needs_review", rules, note, flags=fl)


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
    if c.income is None or au is None:
        return R(k, "missing_info", rules, missing=income_missing(c, au), flags=fl)
    lim, lf = (TANF_MAX_EARNED.get(au, TANF_MAX_EARNED[10]), [])
    # Intake asks one total income, which is at least the earned income: under the limit passes the earned-income
    # screen; over it may be unearned income the limit doesn't count, so DSHS decides.
    ok = c.income <= lim
    note = f"Total income ${c.income} {'<=' if ok else '>'} max earned ${lim} for {au}."
    fl += lf + [border(c.income, lim), "total_income_used_as_earned"]
    g = immigration_gate(c, k, rules, ok, note, fl, bool(c.kids) or c.st == "postpartum")
    if g:
        return g
    if not ok:
        if c.p.get("employment") in ("not_working", "in_school", "student"):
            return R(k, "needs_review", rules, note + " Not working, so this may be unearned income, which this limit "
                     "doesn't count. DSHS decides.", flags=fl)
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
        if c.p.get("housing_status") in HOMELESS:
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
    cat = [b for b in ("tanf", "ssi", "snap") if b in c.ben] + (["homeless"] if c.p.get("housing_status") in HOMELESS else [])
    if cat:
        fl = ["slot_limited"] + (["homeless_incl_doubled_up", "expectant_family_homeless_rule_unverified"] if "homeless" in cat else [])
        if "homeless" in cat:
            rules.append(("ehs-homeless-001", "headstart-homeless-faq"))
        return R(k, "likely_fit", rules, f"Categorically eligible via {', '.join(cat)}. Programs must prioritize families experiencing homelessness (incl. doubled up); slots are limited.", flags=fl)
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


# ------------------------------------------------------------------ run 3 programs
WCCC_60_SMI = {2: 4991, 3: 6166, 4: 7340, 5: 8515, 6: 9689, 7: 9910, 8: 10130}  # dcyf-wccc-copay-2026, top of 55-60% tier
WORKING = {"full_time", "part_time", "multiple_jobs", "self_employed"}


def wccc(c):
    k = "working_connections_child_care"
    rules = [("wccc-001", "dcyf-wccc"), ("wccc-income-001", "dcyf-wccc-copay-2026")]
    has_kid = c.st == "postpartum" or bool(c.kids and any(a < 13 for a in c.kids))
    if not has_kid and c.st != "pregnant":
        if c.kids is None:
            return R(k, "missing_info", rules, missing=["children_ages"])
        return R(k, "not_eligible", rules, "No child who needs care.")
    emp = c.p.get("employment")
    if emp in UNKNOWN:
        return R(k, "missing_info", rules, missing=["employment"])
    fl = ["wccc_table_read_by_fetcher"]
    if emp == "student":
        fl.append("student_rules_partial")  # HS/GED if 21 or younger, or full-time 2-year/vocational college
    elif emp not in WORKING:
        return R(k, "not_eligible", rules, "Needs an approved activity (work, school, WorkFirst or BFET plan).", flags=fl)
    hh = c.hh_born() if has_kid else c.hh_with_unborn()
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss, flags=fl)
    lim = WCCC_60_SMI.get(max(hh, 2), WCCC_60_SMI[8])
    if c.income > lim:
        return R(k, "not_eligible", rules, f"Income ${c.income} > 60% SMI ${lim} for family of {hh}.", flags=fl + [border(c.income, lim)])
    note = f"Income ${c.income} <= 60% SMI ${lim} for family of {hh}; approved activity: {emp}. Copay depends on income."
    if c.p.get("housing_status") in HOMELESS:
        note += " Families experiencing homelessness can get up to 12 months at no cost."
    fl += [border(c.income, lim), "provider_availability_varies"]
    if not has_kid:
        return R(k, "eligible_later", rules, note, starts=c.due.isoformat() if c.due else "at birth", flags=fl)
    return R(k, "eligible_now", rules, note, flags=fl)


def nemt(c, ah, ahk):
    k = "apple_health_rides"
    rules = [("nemt-001", "wac-182-546-5300"), ("nemt-002", "hca-nemt")]
    if (ah["status"] == "eligible_now" and "already_enrolled" in ah["flags"]) or c.on_medicaid:
        return R(k, "eligible_now", rules, "Apple Health covers rides to covered medical appointments. Book through the regional broker.")
    if ahk["status"] == "eligible_now" and "already_enrolled" in ahk["flags"]:
        return R(k, "eligible_now", rules, "Rides to the baby's covered appointments.")
    if ah["status"] == "eligible_now" or ahk["status"] in ("eligible_now", "eligible_later"):
        return R(k, "eligible_later", rules, "Comes with Apple Health once enrolled.", starts="after Apple Health enrollment", flags=["eligibility_chain"])
    if ah["status"] == "missing_info":
        return R(k, "missing_info", rules, missing=ah["missing_fields"].split(";"))
    return R(k, "not_eligible", rules, "Needs Apple Health.")


def coordinated_entry(c):
    k = "housing_coordinated_entry"
    rules = [("ce-001", "commerce-coordinated-entry"), ("ce-002", "wa-gov-housing")]
    hs = c.p.get("housing_status")
    if hs in UNKNOWN:
        return R(k, "missing_info", rules, missing=["housing_status"])
    if hs in HOMELESS or hs == "at_risk":
        return R(k, "likely_fit", rules, "Housing crisis reported. Coordinated entry assesses and prioritizes; waitlists are common, so also apply for rent help and shelter.",
                 flags=["waitlist_common", "no_published_criteria"])
    return R(k, "not_eligible", rules, "No housing crisis reported.")


def cyshcn(c):
    k = "cyshcn"
    rules = [("cyshcn-001", "doh-cyshcn")]
    v = c.p.get("child_special_health_needs")
    if v == "yes":
        return R(k, "likely_fit", rules, "Local coordinators help families of children with special health care needs find care and resources. No income criteria published.")
    if v in ("not_sure",):
        return R(k, "missing_info", rules, missing=["child_special_health_needs"])
    return R(k, "not_eligible", rules, "No child with special health care needs reported.")


def family_planning_only(c, ah):
    """Apple Health Family Planning Only (WAC 182-532-510). Birth control and family planning visits for people
    who are not pregnant, at or below 260% FPL, and not covered by other Apple Health or (unless seeking
    confidential care at 26 or younger) other insurance. Immigration status does not matter (state-funded
    non-citizen version, hca-fpo-noncitizen). Sterilization and domestic violence are not asked: flagged."""
    k = "family_planning_only"
    rules = [("fpo-wa-001", "wac-182-532-510")]
    fl = ["sterilization_not_asked"]
    if c.st == "not_sure":
        return R(k, "missing_info", rules, missing=["pregnancy_status"])
    if c.st == "pregnant":
        # WAC 182-532-510 (2)(a): not eligible if pregnant. Pregnancy coverage includes family planning after birth.
        return R(k, "not_eligible", rules, "Not while pregnant. Apple Health pregnancy coverage covers birth control after the birth.")
    hh = c.hh_born()
    if hh is None and c.income is not None and c.income <= FPO_260[1]:
        hh, fl = 1, fl + ["household_not_needed"]
    miss = income_missing(c, hh)
    if miss:
        return R(k, "missing_info", rules, missing=miss, flags=fl)
    lim, lf = pct_line(FPO_260, 260, hh)
    rules += [("fpo-wa-income-001", "hca-fpo-brochure-2026-04")]
    fl += lf + [border(c.income, lim)]
    if c.income > lim:
        return R(k, "not_eligible", rules, f"Income ${c.income} > ${lim} (260% of poverty) for {hh}.", flags=fl)
    # (2)(c): not while covered by another Apple Health program that includes family planning.
    if c.st in ("postpartum", "pregnancy_ended_no_birth") and ah["status"] == "eligible_now":
        starts = ""
        if c.st == "postpartum" and c.birth:
            starts = (eom_after(c.birth, 12) + dt.timedelta(days=1)).isoformat()
        return R(k, "eligible_later", rules,
                 f"Apple Health after-pregnancy coverage includes birth control for 12 months after the pregnancy. When it "
                 f"ends, if full Apple Health doesn't apply and income stays at or below ${lim}, Family Planning Only "
                 f"covers birth control for 12 months at a time.", starts=starts or "when after-pregnancy coverage ends",
                 flags=fl)
    if c.on_medicaid:
        return R(k, "not_eligible", rules, "Already on Apple Health, which covers family planning.", flags=fl)
    if c.p.get("insurance") in ("private", "other"):
        # (2)(d) unless (1)(e)(ii) age 26 or younger, or (iii) domestic violence victim, seeking confidential services.
        if c.age is not None and c.age <= 26:
            return R(k, "eligible_now", rules + [("fpo-wa-confidential-001", "wac-182-532-510")],
                     f"Has other insurance, but at {c.age} can get birth control in confidence through Family Planning Only "
                     f"(no bills or notices sent to the policy holder). Income ${c.income} <= ${lim} for {hh}.",
                     flags=fl + ["confidential_services"])
        return R(k, "needs_review", rules,
                 "Has other insurance. Family Planning Only is open to insured people only for confidential care at 26 or "
                 "younger, or for domestic violence survivors (not asked here).", flags=fl + ["dv_not_asked"])
    if c.p.get("insurance") in UNKNOWN:
        return R(k, "missing_info", rules, missing=["insurance"], flags=fl)
    return R(k, "eligible_now", rules,
             f"Not pregnant, income ${c.income} <= ${lim} (260% of poverty) for {hh}, no other coverage. Covers birth control "
             f"and family planning visits for 12 months; immigration status does not matter. Apply at a clinic, by phone "
             f"(1-800-562-3022 ext. 12533) or on form HCA 13-781 (13-0058 for non-citizens).", flags=fl)


# ------------------------------------------------------------------ evaluate (+ declined handling)
FIELD_MAP = {"income": ["household_income_monthly"], "household (adults / children_ages)": ["adults_in_household", "children_ages"]}


def _apply_declines(p, r):
    miss = lst(r["missing_fields"])
    if not miss:
        return r
    declined = [m for m in miss if all(p.get(f) == "declined" for f in FIELD_MAP.get(m, [m]))]
    if not declined:
        return r
    rest = [m for m in miss if m not in declined]
    r["missing_fields"] = ";".join(rest)
    r["flags"] = ";".join(x for x in [r["flags"]] + [f"declined_{m.split(' ')[0]}" for m in declined] if x)
    if not rest:
        r["status"] = "declined"
        r["note"] = (r["note"] + " " if r["note"] else "") + "Client chose not to answer; not followed up unless they raise it."
    return r


def normalize(p):
    """Read older test data written before the 2026-12-05 field cut: wages + other income become the one
    household_income_monthly field. Dropped fields (pregnancy_end_date, infant_insurance, hours_worked_last_12mo,
    pfml_self_employed_opt_in, transport_barrier*) are simply not read."""
    if p.get("household_income_monthly") not in (None, "") or p.get("income_earned_monthly") in (None, ""):
        return p
    e, o = p.get("income_earned_monthly"), p.get("income_other_monthly")
    if i(e) is None:
        total = e  # declined / not_sure carry over
    else:
        total = str(i(e) + (i(o) or 0))
    return {**p, "household_income_monthly": total}


def evaluate(p):
    p = normalize(p)
    c = Ctx(p)
    ah = apple_health_pregnancy(c)
    ahk = apple_health_kids(c)
    bf = basic_food(c)
    out = [ah, ahk, wic(c, ah), bf, paid_leave(c), first_steps(c, ah, ahk),
           cash_assistance(c, "pregnant_women_assistance"), cash_assistance(c, "tanf"),
           lifeline(c, ah, bf), liheap(c), early_head_start(c), nfp(c, ah), perinatal_support(c), diapers(c),
           wccc(c), nemt(c, ah, ahk), coordinated_entry(c), cyshcn(c), family_planning_only(c, ah)]
    for r in out:
        key = {"wic": "wic", "basic_food": "snap"}.get(r["program"])
        if key and key in c.ben and r["status"] != "eligible_now":
            r["note"] = f"Already enrolled. Rules alone: {r['status']}. {r['note']}"
            r["flags"] = ";".join(x for x in [r["flags"], "already_enrolled", f"rules_say_{r['status']}"] if x)
            r["status"], r["starts"], r["missing_fields"] = "eligible_now", "", ""
    return [_apply_declines(p, r) for r in out]


def statuses(p):
    return tuple(r["status"] for r in evaluate(p))


def outcome(p):
    return tuple((r["status"], r["missing_fields"]) for r in evaluate(p))


# ------------------------------------------------------------------ needs layer (ranks, never decides)
NEED_PROGRAMS = {
    "food": ["wic", "basic_food"],
    "housing": ["housing_coordinated_entry", "liheap"],
    "health_coverage": ["apple_health_pregnancy", "apple_health_kids", "first_steps"],
    "money": ["pregnant_women_assistance", "tanf", "basic_food", "paid_family_leave"],
    "childcare": ["working_connections_child_care", "early_head_start"],
    "transportation": ["apple_health_rides"],
    "baby_supplies": ["diaper_program", "wic"],
    "utilities": ["liheap", "lifeline"],
    "phone_internet": ["lifeline"],
    "emotional_support": ["perinatal_support_wa"],
    "time_off_work": ["paid_family_leave"],
    "pregnancy_and_parenting_support": ["nurse_family_partnership", "first_steps", "early_head_start"],
    "child_health": ["cyshcn", "apple_health_kids"],
    "disability_support": [],  # met by disability services sites (data/services/recommend.py), no program here
    # Added after the Kaiser screener comparison. Most are met by local services (data/services NEED_TAGS),
    # not by one of the 18 programs, so they show up under needs_without_any_program in the stats.
    "financial_strain": ["pregnant_women_assistance", "tanf", "basic_food", "paid_family_leave"],
    # Round 6 needs, met by service sites only (passthrough so help_wanted keeps them)
    "social_connection": [], "caregiver_support": [], "pet_care": [], "employment": [], "education": [],
    "legal_help": [], "clothing_household": [], "home_repair_safety": [],
    # Round 7 needs, met by service sites only
    "medications": [], "dental": [], "family_planning": ["family_planning_only"], "quit_tobacco": [], "immunizations": [],
    "child_support": [], "id_documents": [], "car_seat": [], "breast_pump": [],
    # Round 8 needs, met by service sites only
    "hygiene": [], "diabetes": [],
}


def needs(p):
    """Returns (asked_for, screened): needs the client chose, and needs implied by screening answers."""
    asked = set(x for x in lst(p.get("help_wanted")) if x in NEED_PROGRAMS)
    screened = set()
    if p.get("hvs_worried_food") in ("often", "sometimes") or p.get("hvs_food_ran_out") in ("often", "sometimes"):
        screened.add("food")  # Hunger Vital Sign: either item often/sometimes true = positive
    if p.get("housing_status") in HOMELESS or p.get("housing_status") == "at_risk":
        screened.add("housing")
    if p.get("transport") == "none":  # "Transportation (car, transit, none)"
        screened.add("transportation")
    if p.get("financial_strain") in ("very_hard", "somewhat_hard"):
        screened.add("financial_strain")  # AHC HRSN financial strain item
    if p.get("rent_late_12mo") == "yes":
        screened.add("housing")
    if [x for x in lst(p.get("home_problems")) if x not in ("none", "declined")]:
        screened.add("home_repair_safety")  # AHC HRSN housing quality item
    if p.get("child_special_health_needs") == "yes":
        screened.add("child_health")
    if "perinatal_mental_health" in lst(p.get("risk_factors")) or p.get("pregnancy_status") == "pregnancy_ended_no_birth":
        screened.add("emotional_support")
    return asked, screened - asked


GOOD = ("eligible_now", "eligible_later", "likely_fit")


def ranked_steps(p, results):
    """Every actionable program, scored. Needs only change the ORDER."""
    asked, screened = needs(p)
    by = {r["program"]: r for r in results}
    ah = by["apple_health_pregnancy"]
    chain = [r for r in results if "after Apple Health" in r["starts"]]
    steps = []
    for r in results:
        if r["status"] not in GOOD or "already_enrolled" in r["flags"]:
            continue
        if "after Apple Health" in r["starts"] and ah["status"] == "eligible_now":
            continue  # folded into the Apple Health step
        matched = [n for n, progs in NEED_PROGRAMS.items() if r["program"] in progs and n in asked]
        implied = [n for n, progs in NEED_PROGRAMS.items() if r["program"] in progs and n in screened]
        score = 100 * bool(matched) + 60 * bool(implied)
        score += {"eligible_now": 30, "likely_fit": 15, "eligible_later": 10}[r["status"]]
        label = r["label"]
        if r["program"] == "apple_health_pregnancy" and "already_enrolled" not in r["flags"]:
            unlocked = [x["label"] for x in chain]
            score += 25 + 10 * len(unlocked)
            for x in chain:  # Apple Health inherits the needs its unlocks meet
                if any(x["program"] in NEED_PROGRAMS[n] for n in asked):
                    score += 100 * (not matched)
                    matched = matched or ["(via unlocks)"]
            label = "Apply for Apple Health" + (f" (also unlocks {', '.join(unlocked)})" if unlocked else "")
        why = ("you asked for help with " + ", ".join(m.replace("_", " ") for m in matched if not m.startswith("(")) if matched and matched != ["(via unlocks)"]
               else "it unlocks programs you asked about" if matched else
               "your answers suggest it may help" if implied else "")
        steps.append({"program": r["program"], "label": label, "status": r["status"], "starts": r["starts"], "score": score,
                      "why": why, "needs": [m for m in matched if not m.startswith("(")], "waitlist": "waitlist_common" in r["flags"] or "slot_limited" in r["flags"] or "derived_150pct" in r["flags"],
                      "link": SRC[r["source_ids"].split(";")[-1]] if r["source_ids"] else ""})
    order = {"apple_health_pregnancy": 0}
    steps.sort(key=lambda s: (-s["score"], order.get(s["program"], 1), s["label"]))
    return steps


def plan_v3(p, results, top_n=3):
    """Top steps, spread across the needs the client asked for: once a need is covered by a
    pick, another program for only that same need loses its 'asked' bonus for the next picks."""
    steps = ranked_steps(p, results)
    top, rest, covered = [], list(steps), set()
    while rest and len(top) < top_n:
        def eff(st):
            fresh = set(st["needs"]) - covered
            return st["score"] - (100 if st["needs"] and not fresh else 0)
        best = max(rest, key=lambda st: (eff(st), -steps.index(st)))
        top.append(best); rest.remove(best); covered |= set(best["needs"])
    return top, rest


# ------------------------------------------------------------------ follow-up schedule
SHORT_LABEL = {k: v[0] for k, v in PROGRAMS.items()}


def _d(day):
    return day.isoformat()


def follow_ups(p, results, top=None):
    """Navigator task list with dates. Soft 'did they reach you?' checks only for the top steps
    (too many contacts caused drop-off in interviews); dated events for everything that has one."""
    c = Ctx(normalize(p))
    by = {r["program"]: r for r in results}
    top_progs = {t["program"] for t in (top if top is not None else plan_v3(p, results)[0])}
    out = []
    def add(day, what):
        if day >= REF_DATE:  # past events are dropped, not shown as overdue
            out.append((day, what))
    if any("after Apple Health" in r["starts"] for r in results) and "apple_health_pregnancy" in top_progs:
        add(REF_DATE + dt.timedelta(days=30), "Check Apple Health approval, then apply for the programs it unlocks")
    for r in results:
        if r["program"] in top_progs and r["status"] == "likely_fit" and r["program"] != "perinatal_support_wa":
            note = " and ask about the waitlist" if ("waitlist_common" in r["flags"] or "slot_limited" in r["flags"]) else ""
            add(REF_DATE + dt.timedelta(days=14), f"Check whether {r['label']} made contact{note}")
    ask = {}
    for r in results:
        for f in lst(r["missing_fields"]):
            ask.setdefault(f, []).append(SHORT_LABEL.get(r["program"], r["program"]))
    for f, progs in ask.items():
        n = len(progs)
        add(REF_DATE + dt.timedelta(days=7),
            f"Ask about {FIELD_PLAIN.get(f, f)} (needed for {n} program{'s' if n != 1 else ''}: {', '.join(sorted(set(progs)))})")
    if c.st == "pregnant" and c.due:
        if by["paid_family_leave"]["status"] == "eligible_later":
            add(c.due - dt.timedelta(days=30), "Prepare Paid Family Leave claim (bonding leave starts at birth)")
        if by["apple_health_kids"]["status"] == "eligible_later":
            add(c.due, "Add the baby to Apple Health")
        if by["nurse_family_partnership"]["status"] == "likely_fit":
            add(c.due - dt.timedelta(weeks=12), "Last week to enroll in Nurse-Family Partnership (28 weeks)")
        add(c.due + dt.timedelta(days=14), "Re-run the screening after the birth (household and income change)")
    end = c.pregnancy_end()
    if end and by["apple_health_pregnancy"]["status"] == "eligible_now":
        add(eom_after(end, 12) - dt.timedelta(days=30), "After-pregnancy Apple Health ends next month: check other coverage")
    if c.st == "postpartum" and c.birth and by["paid_family_leave"]["status"] == "eligible_now":
        add(add_years(c.birth, 1) - dt.timedelta(days=30), "Bonding leave window closes in 30 days")
    if c.st == "postpartum" and c.birth and by["wic"]["status"] == "eligible_now" and c.p.get("breastfeeding") != "yes":
        add(c.birth + dt.timedelta(days=182), "WIC for the parent ends at 6 months if not breastfeeding (baby continues)")
    out = sorted(set(out))
    return [f"{_d(day)}: {what}" for day, what in out]


# Plain names for missing fields in navigator follow-ups.
FIELD_PLAIN = {
    "income": "household income", "pregnancy_status": "pregnancy status",
    "household (adults / children_ages)": "who lives in the household", "children_ages": "children's ages",
    "child_special_health_needs": "children's health needs",
    "due_date": "due date", "birth_date": "baby's birth date", "immigration_status": "immigration status",
    "age": "age", "employment": "work or school", "first_pregnancy": "whether this is a first pregnancy",
}

# Consumer-facing official pages for the client text (rules cite the legal sources above).
CLIENT_LINK = {
    "apple_health_pregnancy": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/pregnant-individuals",
    "apple_health_kids": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/children",
    "wic": "https://doh.wa.gov/you-and-your-family/wic/wic-eligibility",
    "basic_food": "https://www.washingtonconnection.org",
    "pregnant_women_assistance": "https://www.washingtonconnection.org",
    "tanf": "https://www.washingtonconnection.org",
    "paid_family_leave": "https://paidleave.wa.gov/question/who-is-eligible-for-paid-family-and-medical-leave-can-part-time-or-seasonal-employees-take-leave/",
    "first_steps": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/first-steps-enhanced-services",
    "lifeline": "https://www.usac.org/lifeline/consumer-eligibility/",
    "working_connections_child_care": "https://dcyf.wa.gov/services/earlylearning-childcare/getting-help/wccc",
    "apple_health_rides": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/transportation-services-nonemergency",
    "housing_coordinated_entry": "https://wa.gov/how-to-guides/housing-assistance",
    "early_head_start": "https://dcyf.wa.gov/services/earlylearning-childcare/headstart",
    "liheap": "https://www.commerce.wa.gov/liheap",
    "nurse_family_partnership": "https://changent.org/nfp-moms/",
    "perinatal_support_wa": "https://perinatalsupport.org/warm-line/",
    "diaper_program": "https://www.commerce.wa.gov/community-initiatives/wa-diaper-program/",
    "cyshcn": "https://www.doh.wa.gov/CYSHCN",
    "family_planning_only": "https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/family-planning-only",
}


def client_text(p, top):
    lines = ["Here are your next steps from today's visit:"]
    for n, s in enumerate(top, 1):
        when = f" (from {s['starts']})" if s["starts"] and s["starts"][:2] == "20" else ""
        lines.append(f"{n}. {s['label']}{when}. Official info: {CLIENT_LINK.get(s['program'], s['link'])}")
    lines.append("Reply anytime if something changes. These are screening results, not a final decision.")
    return "\n".join(lines)


# ------------------------------------------------------------------ survey flow (v3)
NEEDS_QUESTIONS = ["help_wanted", "hvs_worried_food", "hvs_food_ran_out", "transport",
                   "financial_strain", "rent_late_12mo", "home_problems"]
QUESTION_ORDER = [  # (field, ask_if, candidates for skip test; None = always ask)
    ("help_wanted", None, None),
    ("pregnancy_status", None, None),
    ("due_date", lambda p: p.get("pregnancy_status") == "pregnant", None),
    ("birth_date", lambda p: p.get("pregnancy_status") == "postpartum", None),
    ("adults_in_household", None, None),
    ("children_ages", None, None),
    ("expected_babies", lambda p: p.get("pregnancy_status") == "pregnant", ["1", "2"]),
    ("household_income_monthly", None, None),
    ("financial_strain", lambda p: "money" not in lst(p.get("help_wanted")), None),
    ("hvs_worried_food", lambda p: "food" not in lst(p.get("help_wanted")), None),
    # Item 2 is skipped once item 1 is positive: the screen is already positive (either item counts).
    ("hvs_food_ran_out", lambda p: "food" not in lst(p.get("help_wanted"))
        and p.get("hvs_worried_food") not in ("often", "sometimes"), None),
    ("housing_status", None, None),
    ("rent_late_12mo", lambda p: p.get("housing_status") in ("stable", "at_risk") and "housing" not in lst(p.get("help_wanted")), None),
    ("home_problems", lambda p: p.get("housing_status") not in ("shelter", "no_steady_place"), None),
    ("transport", None, None),
    ("current_benefits", None, ["", "medicaid;snap;wic;tanf;ssi"]),
    ("insurance", None, ["none", "medicaid", "private"]),
    ("employment", None, None),
    ("child_special_health_needs", lambda p: p.get("pregnancy_status") == "postpartum" or lst(p.get("children_ages")) not in ([], ["not_sure"]), None),
    ("breastfeeding", lambda p: p.get("pregnancy_status") == "postpartum", ["yes", "no"]),
    ("first_pregnancy", None, ["TRUE", "FALSE"]),
    ("age", None, ["16", "30"]),
    ("minor_lives_with_parents", lambda p: (i(p.get("age")) or 99) < 18, None),
    ("risk_factors", None, ["", "perinatal_mental_health"]),
    ("immigration_status", None, ["us_citizen", "lpr_under_5yr", "undocumented"]),
    ("followup_preference", lambda p: lst(p.get("help_wanted")) != ["none_right_now"], None),
]
FIT_PREFS = ["language", "religion", "lgbtq_affirming", "diet", "safety"]  # transport is asked as a needs question


def plan_questions(p, oracle=False):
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
