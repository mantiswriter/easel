#!/usr/bin/env python3
"""Recommend the top 3 nearby service sites per person, from program results plus the services database.

    python3 data/services/recommend.py --personas <run3 personas CSV with eligibility> --out-dir evals/site_recs

Deterministic and explainable: no LLM, no network. Program eligibility comes from the rules engine's output
(the PR 6 run 3 columns <PREFIX>_status / _note / _sources). This file only ranks sites:

    score = need priority   (asked 100, screened 60, otherwise 30 for a need one of their eligible programs
                             meets; the needs layer from engine_v3)
          + eligibility     (eligible_now 30, likely_fit 15, open to anyone 20, eligible_later 10, unsure 5)
          + distance        (in person: up to 30, falling to 0 at the person's travel limit; phone lines: 20)
          + fit             (language spoken +15, LGBTQ+ affirming when wanted +20/+10, free or sliding fee +5)
          + access          (burden_score / 10: confirmed easy-access signs; unknown earns nothing)

Sites are excluded only when they are *clearly* ineligible: every program the site exists to deliver is
`not_eligible` for this person (the engine's note and rule ids are carried through), or the site needs a
status we don't screen for (tribal or migrant/seasonal Head Start). Unknown facts never exclude and never
earn points. Synthetic personas only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import referrals as referrals_lib  # noqa: E402
from lib.taxonomy import COMMUNITIES, COMMUNITY_OF_SOURCE_TEXT, DISABILITIES, expand_communities, site_disabilities  # noqa: E402

# Engine program id -> column prefix in the persona results (PR 6, run 3).
PREFIX = {
    "apple_health_pregnancy": "AH", "apple_health_kids": "AHK", "wic": "WIC", "basic_food": "BF",
    "paid_family_leave": "PFML", "first_steps": "FS", "pregnant_women_assistance": "PWA", "tanf": "TANF",
    "lifeline": "LIFELINE", "liheap": "LIHEAP", "early_head_start": "EHS", "nurse_family_partnership": "NFP",
    "perinatal_support_wa": "PSW", "diaper_program": "DIAPER", "working_connections_child_care": "WCCC",
    "apple_health_rides": "NEMT", "housing_coordinated_entry": "HOUSING", "cyshcn": "CYSHCN", "family_planning_only": "FPO",
}
# Needs layer, same as evals/persona_experiment/v3/engine_v3.py NEED_PROGRAMS (PR 6).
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
    "safety": [],  # no program; met by advocacy sites below
    "disability_support": [],  # no program here; met by disability services (independent living, Parent to Parent, DDA)
    # Round 6: met by service sites only (no engine program)
    "social_connection": [], "caregiver_support": [], "pet_care": [], "employment": [], "education": [],
    "financial_strain": [], "legal_help": [], "clothing_household": [], "home_repair_safety": [],
    # Round 7: health and paperwork needs, met by service sites only
    "medications": [], "dental": [], "family_planning": ["family_planning_only"], "quit_tobacco": [], "immunizations": [],
    "child_support": [], "id_documents": [], "car_seat": [], "breast_pump": [],
    # Round 8
    "hygiene": [], "diabetes": [],
    # Round 18: screened only (no help_wanted code), when risk_factors include substance_use
    "substance_use_support": [],
}
# Optional `home_problems` answers (Kaiser social health screener): each screens in home_repair_safety and is met
# by these tags. Heat is also met by heating-bill help and weatherization.
HOME_PROBLEM_TAGS = {"pests": {"home_repair"}, "mold": {"home_repair"}, "water_leaks": {"home_repair"},
                     "stove": {"home_repair"}, "lead": {"lead_hazard"}, "smoke_alarm": {"smoke_alarm"},
                     "no_heat": {"weatherization", "home_repair"}}  # no_heat also screens utilities (heating-bill help)
# Service tags that meet a need without any program gate.
NEED_TAGS = {
    "food": {"food_bank", "community_fridge", "meal_program", "food_benefit"},
    "baby_supplies": {"diaper_bank", "baby_supplies"},
    "emotional_support": {"perinatal_mental_health", "peer_support", "pregnancy_loss_support", "deaf_mental_health"},
    "pregnancy_and_parenting_support": {"parenting_support", "prenatal_care", "midwife", "doula", "lactation",
                                        "birth_center", "pregnant_postpartum_program"},
    "health_coverage": {"resource_navigation", "health_center"},
    "childcare": {"early_head_start", "head_start", "eceap", "child_care_referral", "child_care_subsidy"},
    "child_health": {"health_center", "primary_care"},
    "money": {"rent_utility_help"},
    "utilities": {"energy_assistance", "rent_utility_help"},
    "housing": {"rent_utility_help", "emergency_shelter"},
    "safety": {"domestic_violence", "sexual_assault"},
    "transportation": {"transit_fare_help", "rides_general"},
    "disability_support": {"disability_services"},
    "social_connection": {"social_connection"},
    "caregiver_support": {"caregiver_support"},
    "pet_care": {"pet_care"},
    "employment": {"employment_services", "bfet"},
    "education": {"adult_education", "bfet"},
    "financial_strain": {"financial_counseling", "tax_prep"},
    "legal_help": {"legal_aid", "tenant_rights", "immigration_legal"},
    "home_repair_safety": {"home_repair", "weatherization", "lead_hazard", "smoke_alarm"},
    "clothing_household": {"free_store"},
    "medications": {"medication_help"},
    "dental": {"dental_care"},
    "family_planning": {"family_planning"},
    "quit_tobacco": {"tobacco_quitline"},
    "immunizations": {"immunization"},
    "child_support": {"child_support"},
    "id_documents": {"id_documents"},
    "car_seat": {"car_seat"},
    "breast_pump": {"breast_pump"},
    "phone_internet": {"internet_device"},
    "hygiene": {"hygiene_center"},
    "diabetes": {"diabetes_education"},
    "substance_use_support": {"substance_use_treatment", "opioid_treatment_program", "pcap", "recovery_support", "naloxone"},
}
# Sites that deliver a program the engine links to several needs still serve only these needs (a LIHEAP agency
# pays heating bills, it does not solve housing; Lifeline is a phone/internet discount, not utility help).
TAG_NEEDS = {"energy_assistance": {"utilities"}, "food_benefit": {"food"}, "bfet": {"employment", "education"}, "tenant_rights": {"legal_help"}, "phone_internet_help": {"phone_internet"},
             "paid_leave": {"time_off_work", "money"}, "benefits_office": {"money", "food"},
             "pregnancy_loss_support": {"emotional_support"}, "deaf_mental_health": {"emotional_support"},
             "internet_device": {"phone_internet"}, "hygiene_center": {"hygiene"}, "diabetes_education": {"diabetes"},
             "recovery_support": {"substance_use_support"}, "naloxone": {"substance_use_support"}}
# A benefits office is where you apply; skip programs the person already receives (current_benefits values).
RECEIVING = {"snap": "basic_food", "tanf": "tanf"}
# Survivor services are suggested only when the person's own answers raise safety (never as a generic match).
SENSITIVE_TAGS = {"domestic_violence", "sexual_assault"}
# A site that only helps people apply or points them elsewhere meets a need indirectly.
INDIRECT_RELATIONS = {"enrollment_help", "refers"}
INDIRECT_TAGS = {"resource_navigation", "food_benefit"}  # food_benefit: extra money at stores, not a place that hands out food
# Sells low-cost computers and internet (not free): counted like a navigator, so a free discount the person qualifies
# for (Lifeline) comes first and the store is a second option.
PURCHASE_TAGS = {"internet_device"}
# A mutual aid group's rent or utility help is small and depends on donations: count it as indirect.
MUTUAL_AID_INDIRECT_TAGS = {"rent_utility_help"}
# Treatment programs are suggested only when the person's answers mention substance use.
SUD_TAGS = {"substance_use_treatment", "opioid_treatment_program", "pcap", "recovery_support", "naloxone"}  # PCAP: for parents who used substances in pregnancy
# Recovery helplines and meeting finders (AA, NA, SMART) and free recreation (community dance, free theatre) point
# people to help or are a lighter option: they count like a navigator, so a direct site for the same need comes first.
SECONDARY_TAGS = {"recovery_support", "naloxone"}  # naloxone: a safety supply, not treatment
HOMELESS = {"doubled_up", "shelter", "no_steady_place", "hotel_motel"}
NO_RENTAL = {"shelter", "no_steady_place"}  # no lease or rent to help with
# Tags whose sites exist to deliver one gated program: if that program is not_eligible, the site is excluded.
GATED_TAGS = {"wic_clinic": "wic", "food_benefit": "basic_food", "paid_leave": "paid_family_leave", "phone_internet_help": "lifeline", "nemt_broker": "apple_health_rides", "coordinated_entry": "housing_coordinated_entry",
              "early_head_start": "early_head_start", "bfet": "basic_food"}
# Programs whose sites exist only to deliver them (First Steps MSS/ICM providers, Nurse-Family Partnership teams):
# a site linked to one with relation "delivers" is excluded when the person is not eligible for it.
PRIVATE_PRACTICE_TAGS = {"doula", "midwife", "lactation", "birth_center", "prenatal_care"}
# WIC gives food and formula, not diapers: it meets baby_supplies only indirectly.
INDIRECT_PROGRAM_NEEDS = {("wic", "baby_supplies")}
# Programs that Apple Health pays for but that are not coverage themselves (support services for people already enrolled).
COVERAGE_SUPPORT_ONLY = {"first_steps"}
DELIVERY_ONLY_PROGRAMS = {"first_steps", "nurse_family_partnership"}
# Needs a status we don't screen for. Tribal programs stay link-level (data sovereignty).
NOT_SCREENED_TAGS = {"aian_head_start": "Tribal Head Start: eligibility set by the tribe; link only",
                     "migrant_seasonal_head_start": "Migrant and Seasonal Head Start: needs farmworker family status, which we don't ask"}
STATUS_POINTS = {"eligible_now": 30, "likely_fit": 15, "eligible_later": 10, "needs_review": 5, "missing_info": 5}
GOOD = {"eligible_now", "likely_fit", "eligible_later"}
NONCITIZEN = {"lpr_5yr_plus", "lpr_under_5yr", "refugee_asylee", "other_lawfully_present", "daca", "undocumented"}
TRAVEL_KM = {"none": 5, "public_transit": 15, "rideshare": 20, "car": 40, "": 15}
LANG_ALIASES = {"Chinese": {"Chinese", "Mandarin", "Cantonese"}, "Sign language": {"Sign language", "ASL"}}


def lst(v):
    return [x.strip() for x in (v or "").split(";") if x.strip()]


def km(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p = math.pi / 180
    h = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


AREA_CENTROIDS = Path(__file__).resolve().parent / "geo" / "area_centroids.json"


class Places:
    """Approximate locations from our own data: mean coordinates of sites per ZIP and per county.

    With frozen=True (the real build and the demo), areas in geo/area_centroids.json keep their frozen point, so a
    person's assumed location does not move when rows are added or removed; areas not in it use the live mean."""

    def __init__(self, services, frozen=False):
        z, c, t = defaultdict(list), defaultdict(list), defaultdict(list)
        for s in services:
            if s["lat"] is not None and s["lon"] is not None:
                if s["city"]:
                    t[s["city"].lower()].append((s["lat"], s["lon"]))
                if s["zip"]:
                    z[s["zip"]].append((s["lat"], s["lon"]))
                if s["county"]:
                    c[s["county"]].append((s["lat"], s["lon"]))
        mean = lambda pts: (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))  # noqa: E731
        self.zip = {k: mean(v) for k, v in z.items()}
        self.county = {k: mean(v) for k, v in c.items()}
        self.city = {k: mean(v) for k, v in t.items()}
        if frozen and AREA_CENTROIDS.exists():
            base = json.loads(AREA_CENTROIDS.read_text())
            for attr in ("zip", "county", "city"):
                getattr(self, attr).update({k: tuple(v) for k, v in base[attr].items()})

    def of_person(self, zip_, county):
        if zip_ in self.zip:
            return self.zip[zip_], "zip"
        return self.county.get(county), "county"

    def of_site(self, s):
        if s["lat"] is not None and s["lon"] is not None:
            return (s["lat"], s["lon"]), "exact"
        if s["zip"] in self.zip:
            return self.zip[s["zip"]], "zip"
        if (s["city"] or "").lower() in self.city:
            return self.city[s["city"].lower()], "city"
        if s["county"] in self.county:
            return self.county[s["county"]], "county"
        return None, None


def needs(p):
    asked = {x for x in lst(p.get("help_wanted")) if x in NEED_PROGRAMS}
    screened = set()
    if p.get("hvs_worried_food") in ("often", "sometimes") or p.get("hvs_food_ran_out") in ("often", "sometimes"):
        screened.add("food")
    if p.get("housing_status") in HOMELESS or p.get("housing_status") == "at_risk":
        screened.add("housing")
    if p.get("transport") == "none":
        screened.add("transportation")
    if "intimate_partner_violence" in lst(p.get("risk_factors")):
        screened.add("safety")
    if "substance_use" in lst(p.get("risk_factors")):  # treatment and recovery support, offered only on this answer
        screened.add("substance_use_support")
    if p.get("child_special_health_needs") == "yes":
        screened.add("child_health")
    if "perinatal_mental_health" in lst(p.get("risk_factors")) or p.get("pregnancy_status") == "pregnancy_ended_no_birth":
        screened.add("emotional_support")
    if person_disabilities(p) or p.get("child_special_health_needs") == "yes":
        screened.add("disability_support")
    if [x for x in lst(p.get("home_problems")) if x in HOME_PROBLEM_TAGS]:
        screened.add("home_repair_safety")
    if "no_heat" in lst(p.get("home_problems")):
        screened.add("utilities")
    if p.get("housing_status") == "at_risk":  # a renter worried about eviction: tenant legal help
        screened.add("legal_help")
    return asked, screened - asked


def program_result(p, prog):
    k = PREFIX[prog]
    return {"program": prog, "status": p.get(f"{k}_status") or "", "note": p.get(f"{k}_note") or "",
            "rule_ids": lst(p.get(f"{k}_sources")), "starts": p.get(f"{k}_starts") or ""}


def serves_area(s, county):
    return s["county"] == county or county in s["service_area"] or "statewide" in s["service_area"]


def remote(s):
    return bool(s["modality"]) and "in_person" not in s["modality"]


_VETERAN = re.compile(r"\bveterans?\b", re.I)
_AGE_RANGE = re.compile(r"(?:ages?|between|adults?)\s*(\d+(?:\.\d+)?)\s*(?:-|to|and)\s*(\d+)", re.I)
_TO_AGE = re.compile(r"\bto age (\d+)", re.I)
_NO_KIDS = re.compile(r"non-parenting|(?<!with or )without children", re.I)
# School-based health centers (named for a school or "SBHC") mainly serve that school's students.
_SCHOOL_BASED = re.compile(r"\b(school[- ]based|SBHC|(elementary|middle|junior high|high|secondary) school|school district)\b", re.I)
# "from pregnancy to the child's 5th birthday", "children up to their 4th birthday"
_CHILD_LIMIT = re.compile(r"(?:to|until|up to)\s+(?:the|their|a)?\s*(?:child'?s?|children'?s?|baby'?s?)?\s*(\d+)(?:st|nd|rd|th) birthday", re.I)
_DISABILITY_FAMILIES = re.compile(r"(?:parents|families) of (?:a )?(?:child|children|kids) with (?:a )?(?:disabilit|special)", re.I)
_HOMELESS_ONLY = re.compile(r"\bfor (?:[\w-]+ ){0,4}?(?:families|people|individuals)(?: with children)? (?:facing|experiencing) homelessness", re.I)
# HRSA lists dental-only sites with the same tags as medical clinics; a dental clinic doesn't meet child health.
_DENTAL_ONLY = re.compile(r"\bdental\b", re.I)
_MEDICAL = re.compile(r"\b(medical|health center|family medicine|pediatric|clinic and|primary care)\b", re.I)
# Groups for LGBTQIA+ people (not just affirming of them): offered only when the person asks for LGBTQ+ affirming care.
_LGBTQ_TERM = r"(?:LGBTQ\w*\+?|queer|trans(?:gender)?|gender nonconforming)"
_LGBTQ_FOR = re.compile(r"\bfor (?:[\w-]+ ){0,3}?" + _LGBTQ_TERM + r"\b|\bcentering\b[^.]*\btrans\b", re.I)
_LGBTQ_NAME = re.compile(r"\b(?:queer|trans|LGBTQ\w*|gender center)\b", re.I)
_LGBTQ_POP = re.compile(_LGBTQ_TERM + r"|\ballies\b", re.I)
_HEN_ONLY = re.compile(r"\bHEN clients only\b", re.I)
_LANG_ONLY = re.compile(r"\b(Spanish|Russian|Vietnamese|Somali|Chinese|Korean|Ukrainian)-language\b")
# Rent help that says it cannot pay utilities alone ("program cannot serve utilities only", "Not for utilities only").
_NO_UTILITIES = re.compile(r"\b(?:cannot serve|not for) utilities only\b", re.I)
# A service area the provider states as ZIP codes ("For ZIP 98003 or 98023 (and parts of 98001 and 98422)").
# Partly served ZIPs count as served; a person with no ZIP is never excluded.
_ZIP_ONLY = re.compile(r"\bfor ZIPs? (\d{5}(?:[^.;]{0,40}?\b\d{5})*)", re.I)
# A Medicaid plan's own extra benefit (value-added benefit): only that plan's members get it, and intake does not ask
# which plan the person has, so it never counts as meeting a need directly (it ranks like a navigator line).
_PLAN_ONLY = re.compile(r"\bOnly for people whose Apple Health plan is\b", re.I)
_DADS_ONLY = re.compile(r"\b(?:fatherhood group|group for dads|for dads-to-be and dads)\b", re.I)


def stated_restrictions(s):
    """Population limits the source states in the site's own name or notes (never guessed)."""
    t = " ".join(x for x in (s.get("name"), s.get("eligibility_notes")) if x)
    r = {}
    m = _AGE_RANGE.search(t)
    if m:
        r["age"] = (float(m.group(1)), float(m.group(2)))
    elif _TO_AGE.search(t):
        r["age"] = (0.0, float(_TO_AGE.search(t).group(1)))
    if _NO_KIDS.search(t):
        r["no_children"] = True
    if _VETERAN.search(s.get("name") or ""):
        r["veterans"] = True
    if _SCHOOL_BASED.search(s.get("name") or "") or (s.get("attributes") or {}).get("location_setting") == "Co-located with School":
        r["school_based"] = True
    if _DISABILITY_FAMILIES.search(" ".join([t] + list(s.get("populations_served") or []))):
        r["child_disability"] = True
    nm = s.get("name") or ""
    if _DENTAL_ONLY.search(nm) and not _MEDICAL.search(nm):
        r["dental_only"] = True
    pops = list(s.get("populations_served") or [])
    if (_LGBTQ_FOR.search(s.get("eligibility_notes") or "") or _LGBTQ_NAME.search(nm)
            or (pops and all(_LGBTQ_POP.search(x) for x in pops))):
        r["lgbtq_only"] = True
    if _HOMELESS_ONLY.search(t):
        r["homeless_only"] = True
    lims = [int(x) for x in _CHILD_LIMIT.findall(t)]
    if lims:
        r["child_under"] = max(lims)
        r["pregnancy_ok"] = bool(re.search(r"pregnan", t, re.I))
    if _HEN_ONLY.search(t):
        r["hen_only"] = True  # Housing and Essential Needs referral required (DSHS incapacity criteria)
    if _NO_UTILITIES.search(t):
        r["no_utilities"] = True
    m = _ZIP_ONLY.search(t)
    if m:
        r["zips"] = set(re.findall(r"\d{5}", m.group(1)))
    if _PLAN_ONLY.search(t):
        r["plan_only"] = True
    if _DADS_ONLY.search(t):
        r["dads_only"] = True  # intake is for the pregnant or postpartum person
    m = _LANG_ONLY.search(t)
    if m:
        r["language_only"] = m.group(1)  # e.g. a group held in Spanish
    return r


def is_parent(p):
    return p.get("pregnancy_status") in ("pregnant", "postpartum") or bool(lst(p.get("children_ages")))


def evaluate_site(s, p, res, asked, screened, implied=frozenset()):
    """Return (kind, info): kind is 'candidate', 'excluded' or 'skip'."""
    # Limits the source states for this site (veterans, age band, no children, HEN referral only).
    lim = stated_restrictions(s)
    if lim.get("veterans") and p.get("veteran") not in ("yes", "true", "TRUE", True):
        return "skip", "for veterans only"
    age = str(p.get("age") or "")
    if "age" in lim and age.isdigit() and not (lim["age"][0] <= int(age) <= lim["age"][1]):
        return "skip", f"for ages {lim['age'][0]:g} to {lim['age'][1]:g}"
    if lim.get("no_children") and is_parent(p):
        return "skip", "for people without children"
    if "child_under" in lim:
        kids = [int(a) for a in lst(p.get("children_ages")) if a.isdigit()]
        ok = (any(a < lim["child_under"] for a in kids) or p.get("pregnancy_status") == "postpartum"
              or (lim["pregnancy_ok"] and p.get("pregnancy_status") == "pregnant"))
        if not ok:
            return "skip", f"for families with a child under {lim['child_under']}"
    if lim.get("child_disability") and p.get("child_special_health_needs") != "yes":
        return "skip", "for parents of a child with a disability"
    dis = site_disabilities(s.get("attributes"))
    if dis:  # a disability-specific site (attributes.disabilities_served, in the source's words)
        mine = person_disabilities(p)
        attrs = s.get("attributes") or {}
        if "any" in dis:
            if attrs.get("disability_only") and not mine:
                return "skip", "for people with a disability (offered when the person says they have one)"
        else:
            # The person's own answer, or a depression/anxiety screen for mental health groups (NAMI)
            if "perinatal_mental_health" in lst(p.get("risk_factors")):
                mine = mine | {"mental_health"}
            # A sign-language user is served by a Deaf center whose staff sign, whether or not they named a disability.
            signs = set(s.get("languages") or []) & LANG_ALIASES.get(p.get("language") or "", set())
            if not dis & mine and not signs and not (attrs.get("serves_families") and p.get("child_special_health_needs") == "yes"):
                return "skip", "for people with " + "; ".join(attrs.get("disabilities_served") or [])
    only_when = (s.get("attributes") or {}).get("only_when")
    if only_when and str(p.get(only_when) or "").lower() not in ("yes", "true", "1"):
        # A group for one situation (a baby in the NICU, a pregnancy loss) that intake does not ask about yet: kept in
        # the data for navigators to find, offered only when an answer of that name is "yes".
        return "skip", f"for people who answer yes to {only_when}"
    if (s.get("attributes") or {}).get("community_only") and not site_communities(s) & person_communities(p):
        # A peer group whose own page says it is for one community (e.g. "identifies as Black or African-American")
        return "skip", "for " + "; ".join(s.get("culturally_specific_for") or []) + " (offered when the person names that community)"
    if lim.get("lgbtq_only") and p.get("lgbtq_affirming") != "required":
        return "skip", "for LGBTQIA+ people (offered when the person asks for LGBTQ+ affirming care)"
    if lim.get("homeless_only") and p.get("housing_status") not in HOMELESS | {"at_risk"}:
        return "skip", "for families facing homelessness"
    if (any(pg["program_id"] == "first_steps" and pg["relation"] == "delivers" for pg in s["programs"])
            and p.get("insurance") in ("private", "other")):
        return "skip", "First Steps is for people with Apple Health"
    if lim.get("school_based"):  # we don't know which school the children attend
        return "skip", "school-based clinic, mainly for its own students"
    if lim.get("hen_only") and p.get("hen_referral") not in ("yes", True):
        return "skip", "Housing and Essential Needs clients only"
    if lim.get("dads_only"):
        return "skip", "group for fathers"
    if lim.get("zips") and p.get("zip") and str(p["zip"])[:5] not in lim["zips"]:
        return "skip", "serves only ZIP " + ", ".join(sorted(lim["zips"]))
    if lim.get("language_only") and (p.get("language") or "English") != lim["language_only"]:
        return "skip", f"held in {lim['language_only']}"
    if ((s.get("attributes") or {}).get("dshs_category") == "Culturally and Community Specific"
            and not site_communities(s) & person_communities(p)):
        # DSHS lists these DV programs for particular communities (e.g. Deaf survivors, one immigrant community);
        # offered only when the person chose that community on the optional question; otherwise a navigator offers them.
        return "skip", "culturally specific program; offered by a navigator"
    tags = set(s["service_tags"])
    for t, why in NOT_SCREENED_TAGS.items():
        if t in tags and not (tags - set(NOT_SCREENED_TAGS) - {"head_start", "early_head_start"}):
            return "skip", why
    if tags == {"head_start"}:  # preschool for ages 3-5 only
        if not any(3 <= a <= 5 for a in (int(x) for x in lst(p.get("children_ages")) if x.isdigit())):
            return "skip", "Head Start preschool is for ages 3 to 5"
    if tags == {"eceap"}:  # state preschool for ages 3-4
        if not any(3 <= a <= 4 for a in (int(x) for x in lst(p.get("children_ages")) if x.isdigit())):
            return "skip", "ECEAP preschool is for ages 3 and 4"
    attrs = s.get("attributes") or {}
    amin, amax, age = attrs.get("age_min"), attrs.get("age_max"), str(p.get("age") or "")
    if (amin or amax) and age.isdigit() and ((amin and int(age) < amin) or (amax and int(age) > amax)):
        return "skip", f"site serves ages {amin or 0}-{amax or 'up'} only"
    if tags & SENSITIVE_TAGS and "safety" not in asked | screened:
        return "skip", "survivor services are offered only when the person's answers point to a safety need"
    if tags & SUD_TAGS and "substance_use" not in lst(p.get("risk_factors")):
        return "skip", "substance use treatment and recovery support are offered only when the person's answers mention substance use"
    linked = [(x["program_id"], x["relation"]) for x in s["programs"] if x["program_id"] in PREFIX]
    gated = [GATED_TAGS[t] for t in tags if t in GATED_TAGS]
    statuses = {pid: res[pid] for pid, _ in linked}
    for g in gated:
        statuses.setdefault(g, res[g])
    open_tags = tags - set(GATED_TAGS) - {"head_start", "statewide"}
    if gated and not open_tags and all(statuses[g]["status"] == "not_eligible" for g in gated):
        return "excluded", [statuses[g] for g in gated]
    only = [pid for pid, rel in linked if pid in DELIVERY_ONLY_PROGRAMS and rel == "delivers"]
    if only and all(res[pid]["status"] == "not_eligible" for pid in only):
        return "excluded", [res[pid] for pid in only]
    if "benefits_office" in tags:
        have = {RECEIVING[b] for b in lst(p.get("current_benefits")) if b in RECEIVING}
        statuses = {pid: v for pid, v in statuses.items() if pid not in have}
    # needs met
    met = []
    for n in asked | screened | implied:
        if any(pid in NEED_PROGRAMS[n] and statuses[pid]["status"] in GOOD | {"needs_review", "missing_info"}
               for pid in statuses) or (NEED_TAGS.get(n, set()) & tags):
            met.append(n)
    # Rent help needs a rental to keep: for someone in a shelter or with no steady place it does not meet housing
    # unless the site also offers shelter or a housing program.
    if ("housing" in met and p.get("housing_status") in NO_RENTAL and not (tags & (NEED_TAGS["housing"] - {"rent_utility_help"}))
            and not any(pid in NEED_PROGRAMS["housing"] and statuses[pid]["status"] in GOOD | {"needs_review", "missing_info"}
                        for pid in statuses)):
        met.remove("housing")
    # Home problems (Kaiser screener): a site meets home_repair_safety only if it fixes one of the problems named.
    probs = [x for x in lst(p.get("home_problems")) if x in HOME_PROBLEM_TAGS]
    if "home_repair_safety" in met and probs and not tags & set().union(*(HOME_PROBLEM_TAGS[x] for x in probs)):
        met.remove("home_repair_safety")
    limits = [TAG_NEEDS[t] for t in tags if t in TAG_NEEDS]
    if limits:
        met = [n for n in met if n in set().union(*limits)]
    # Help applying for health coverage: a health center or a navigator whose only job is that. A food bank or a
    # First Steps support program that also points people to resources does not meet the coverage need.
    if "health_coverage" in met and "health_center" not in tags and tags - {"resource_navigation", "statewide"}:
        if not any(pid in NEED_PROGRAMS["health_coverage"] and pid not in COVERAGE_SUPPORT_ONLY
                   and statuses[pid]["status"] in GOOD | {"needs_review", "missing_info"} for pid in statuses):
            met.remove("health_coverage")
    if stated_restrictions(s).get("no_utilities") and "utilities" in met:
        met.remove("utilities")  # rent help that cannot pay a utility bill on its own
    if stated_restrictions(s).get("dental_only") and "child_health" in met:
        met.remove("child_health")  # dental care only (HRSA lists dental sites with medical tags)
    if not met:
        return "skip", "meets none of this person's needs"
    # Direct = the site itself delivers the help (a food bank for food, a WIC clinic for WIC).
    # Indirect = it only helps people apply or points elsewhere (hotlines, navigators, enrollment help).
    relation = {pid: rel for pid, rel in linked}
    direct = []
    # a program reached only through an indirect tag's gate (SNAP Produce Match -> Basic Food) is not delivered here
    gate_only = {GATED_TAGS[t] for t in tags & INDIRECT_TAGS if t in GATED_TAGS} - set(relation)
    for n in met:
        via_tag = NEED_TAGS.get(n, set()) & (tags - INDIRECT_TAGS - PURCHASE_TAGS - SECONDARY_TAGS - (MUTUAL_AID_INDIRECT_TAGS if "mutual_aid" in tags else set()))
        via_prog = any(pid in NEED_PROGRAMS[n] and statuses[pid]["status"] in GOOD | {"needs_review", "missing_info"}
                       and relation.get(pid, "delivers") not in INDIRECT_RELATIONS
                       and (pid, n) not in INDIRECT_PROGRAM_NEEDS for pid in statuses if pid not in gate_only)
        if (via_tag or via_prog) and not stated_restrictions(s).get("plan_only"):
            direct.append(n)
    best = max((STATUS_POINTS.get(v["status"], 0) for v in statuses.values()), default=0)
    elig = best if statuses and not open_tags else max(best, 20)
    elig_label = (max(statuses.values(), key=lambda v: STATUS_POINTS.get(v["status"], 0))["status"]
                  if statuses and best >= 20 or (statuses and not open_tags) else "open to anyone")
    return "candidate", {"met": sorted(met), "direct": sorted(direct), "elig": elig, "elig_label": elig_label, "statuses": statuses}


# Optional `contact_preference` answer -> site modality (lib/taxonomy.py MODALITIES).
CONTACT_MODALITY = {"call": "phone", "text_or_online": "virtual", "in_person": "in_person"}
MODALITY_WORDS = {"phone": "phone", "virtual": "online", "in_person": "in person"}
COMMUNITY_CHOICES = {k: v[0] for k, v in COMMUNITIES.items()}  # optional `community` answer (lib/taxonomy.py)


def site_communities(s):
    """Community codes a site is run for, from the exact wording its own page uses (blank = none known)."""
    out = set()
    for w in s.get("culturally_specific_for") or []:
        out |= COMMUNITY_OF_SOURCE_TEXT.get(w, set())
    return out


def person_communities(p):
    """What the person chose on the optional question, with parent groups. Skipped or declined = empty."""
    v = p.get("community") or []
    if isinstance(v, str):
        v = [x.strip() for x in v.split(";") if x.strip()]
    return expand_communities({x for x in v if x in COMMUNITIES})


def expand_down(codes):
    """The codes plus every community inside them (African -> Ethiopian, Eritrean, Somali)."""
    out = set(codes)
    for k, (_, parent) in COMMUNITIES.items():
        c = parent
        while c:
            if c in codes:
                out.add(k)
            c = COMMUNITIES[c][1] if c in COMMUNITIES else None
    return out


def person_disabilities(p):
    """Disability codes the person chose on the optional `disability` question (plus Deaf if they chose the Deaf
    community). Skipped, declined or none = empty. Never inferred from anything else."""
    v = p.get("disability") or []
    if isinstance(v, str):
        v = [x.strip() for x in v.split(";") if x.strip()]
    out = {x for x in v if x in DISABILITIES}
    if "deaf" in person_communities(p):
        out.add("deaf")
    return out


def recommend(p, services, places, top_n=3):
    res = {prog: program_result(p, prog) for prog in PREFIX}
    asked, screened = needs(p)
    # Needs met by a program they qualify for, even if not asked: ranked below what they asked for.
    implied = {n for n, progs in NEED_PROGRAMS.items() if any(res[x]["status"] in GOOD for x in progs)} - asked - screened
    home, home_prec = places.of_person(p.get("zip"), p.get("county"))
    limit = TRAVEL_KM.get(p.get("transport") or "", 15)
    lang = p.get("language") or "English"
    want_lgbtq = p.get("lgbtq_affirming") or "no_preference"
    want_comm = person_communities(p)
    own_comm = {x for x in lst(p.get("community")) if x in COMMUNITIES} if isinstance(p.get("community"), str) else set(p.get("community") or []) & set(COMMUNITIES)
    want_dis = person_disabilities(p)
    cands, excluded = [], defaultdict(lambda: {"sites": 0})
    for s in services:
        if not serves_area(s, p.get("county")):
            if remote(s):  # a phone or online service limited to other counties does not serve this person
                continue
            if s["service_area"]:  # the source names the counties it serves, and this county is not one
                continue
            loc, _ = places.of_site(s)
            if not (home and loc and km(home, loc) <= 40):
                continue
        lok = (s.get("attributes") or {}).get("local_only_km")
        if lok:  # a city or fire district program for its own residents: only near the site, and only when we
            loc, _ = places.of_site(s)  # know the person's zip (a county midpoint says nothing about the district)
            if not (home and home_prec == "zip" and loc and km(home, loc) <= lok):
                continue
        kind, info = evaluate_site(s, p, res, asked, screened, implied)
        if kind == "excluded":
            for r in info:
                e = excluded[r["program"]]
                e.update(program=r["program"], reason=r["note"], rule_ids=r["rule_ids"])
                e["sites"] += 1
            continue
        if kind != "candidate":
            continue
        met = set(info["met"])
        need_pts = 100 * bool(met & asked) + 60 * bool(met & screened) + 30 * bool(met & implied and not met & (asked | screened))
        score = need_pts + info["elig"]
        why = []
        dist, prec = None, None
        if remote(s):
            score += 20
        else:
            loc, prec = places.of_site(s)
            if home and loc:
                dist = round(km(home, loc), 1)
                if dist <= limit:
                    score += 30 * max(0.0, 1 - dist / limit)
                elif not (p.get("county") in s["service_area"] and {"phone", "virtual"} & set(s["modality"])):
                    score -= 40  # too far to go; a regional office that names this county and answers by phone is not
            # unknown location: no distance points, no penalty
        langs = set(s["languages"])
        if lang not in ("English", "", "declined") and langs & LANG_ALIASES.get(lang, {lang}):
            score += 15
            why.append(f"staff speak {lang}")
        if "lgbtq_affirming" in s["fit_tags"] and want_lgbtq in ("required", "preferred"):
            score += 20 if want_lgbtq == "required" else 10
            why.append("LGBTQ+ affirming")
        comm = site_communities(s) & want_comm
        if comm:  # a preference: adds points, never removes a site and never lowers one that names no community
            # the community the person chose, or one inside it, counts in full; a broader group it belongs to
            # (East African for Somali, communities of color) counts less, so it does not push out a site in their language
            score += 25 if site_communities(s) & expand_down(own_comm) else 10
            why.append("run for your community (" + "; ".join(s["culturally_specific_for"]) + ")")
        sdis = site_disabilities(s.get("attributes"))
        pref = bool(comm) + bool(want_dis and sdis & want_dis)  # how many of the person's preferences it matches
        if want_dis and sdis & want_dis:  # a preference, like community: ranks only
            score += 25
            why.append("serves people with your disability (" + "; ".join(DISABILITIES[d].lower() for d in sorted(sdis & want_dis)) + ")")
        if lang == "Sign language" and langs & LANG_ALIASES[lang]:
            score += 25  # without an interpreter a spoken-language service is hard to use: signing staff rank like a
            pref += 1  # chosen community or disability, and are worth a second option
        tags_s = set(s["service_tags"])
        if "pcap" in tags_s and "substance_use" in lst(p.get("risk_factors")):
            score += 15  # PCAP is built for parents who used alcohol or drugs in pregnancy: before a general program
            why.append("for parents who used alcohol or drugs during pregnancy")
        if "immigration_legal" in tags_s and "legal_help" in asked and p.get("immigration_status") in NONCITIZEN:
            score += 15  # an immigration lawyer before a general legal line for someone who is not a citizen
            why.append("immigration legal help")
        if "perinatal_mental_health" in s["service_tags"] and "emotional_support" in (asked | screened) and p.get("pregnancy_status") in ("pregnant", "postpartum"):
            score += 10  # a perinatal mood service before a general mental health group
        how = {CONTACT_MODALITY[x] for x in lst(p.get("contact_preference")) if x in CONTACT_MODALITY}
        if how & set(s["modality"]):  # optional `contact_preference`: ranks only
            score += 10
            why.append("can be reached the way you prefer (" + ", ".join(sorted(MODALITY_WORDS[m] for m in how & set(s["modality"]))) + ")")
        no_subsidy = [pid for pid, v in info["statuses"].items() if v["status"] == "not_eligible"]
        if no_subsidy and info["elig_label"] == "open to anyone":
            why.append("not eligible for " + ", ".join(x.replace("_", " ") for x in no_subsidy) + "; may cost money")
        if "transportation" in met & asked and {"rides_general", "transit_fare_help"} & set(s["service_tags"]):
            score += 40  # asked for rides: a bus, dial-a-ride or fare help goes anywhere; Apple Health rides only to medical visits
        if s["cost"] in ("free", "sliding_scale"):
            score += 5
            why.append("free" if s["cost"] == "free" else "sliding fee")
        score += (s.get("burden_score") or 0) / 10
        # For pregnancy and parenting support, prefer community programs (home visiting, First Steps, family resource
        # centers, parent groups) over a private practice that bills for care and has no stated free or sliding fee.
        if (info["met"] == ["pregnancy_and_parenting_support"] and set(s["service_tags"]) <= PRIVATE_PRACTICE_TAGS
                and s["cost"] not in ("free", "sliding_scale")):
            score -= 25
            private_pen = 25
        else:
            private_pen = 0
        cands.append({"s": s, "score": round(score, 1), "other": round(score - need_pts, 1), "private_pen": private_pen, "met": info["met"], "direct": info["direct"], "elig_label": info["elig_label"],
                      "statuses": info["statuses"], "screened": screened, "km": dist, "km_precision": prec, "why": why, "pref": pref})
    cands.sort(key=lambda c: (-c["score"], c["km"] if c["km"] is not None else 999, c["s"]["name"]))
    # Pick top N spread across needs and kinds of place.
    top, cov_direct, cov_any, kinds, orgs = [], set(), set(), set(), set()
    pool = list(cands)
    # Urgent needs come first when three picks can't cover everything: safety, and housing for someone without a
    # steady place or at risk of losing one.
    urgent = (asked | screened) & ({"safety"} | ({"housing"} if p.get("housing_status") in HOMELESS | {"at_risk"} else set()))
    while pool and len(top) < top_n:
        def eff(c):
            # Marginal value: each asked need this pick would newly cover is worth 100, each screened need 60.
            # So a pick that covers two uncovered asked needs beats one that repeats a covered need.
            # A site that meets a need directly is worth full points; a hotline or navigator that only helps
            # people apply is worth 40%, so it takes a slot only when no direct site covers that need.
            # A site that meets directly a need a hotline covered only indirectly still gains 70% of the points.
            d = set(c["direct"])
            fd = d - cov_any
            fu = (d & cov_any) - cov_direct
            fi = set(c["met"]) - d - cov_any
            gain = (100 * len(fd & asked) + 60 * len(fd & screened) + 70 * len(fu & asked) + 42 * len(fu & screened)
                    + 40 * len(fi & asked) + 24 * len(fi & screened)
                    + 40 * len((fd | fu) & urgent) + 15 * len(fi & urgent))
            if not gain and d & asked:
                gain = 30  # a second direct option for something they asked for beats an unasked need,
                # but not a first (even indirect) option for another asked need (40)
            if not gain and set(c["met"]) & asked and set(c["s"]["service_tags"]) & PURCHASE_TAGS:
                gain = 45  # a low-cost store as the next option after the free discount
            if not gain and c["pref"] and set(c["met"]) & (asked | screened):
                gain = 30 * c["pref"]  # run for the person's chosen community or disability: worth a second option,
                # even when it is a navigator (a community center that helps people apply)
            if not gain and (set(c["met"]) - cov_any) & implied:
                gain = 20
            # The private-practice penalty only applies until a community option for that need is picked.
            back = c["private_pen"] if set(c["met"]) <= cov_direct else 0
            # A second site of an organization already picked repeats what that organization offers: prefer another one.
            same_org = 40 if (c["s"].get("org") or "") and c["s"]["org"] in orgs else 0
            return gain + c["other"] + back - (50 if _kind(c["s"]) in kinds else 0) - same_org
        best = max(pool, key=lambda c: (eff(c), -pool.index(c)))
        top.append(best)
        cov_any |= set(best["met"])
        cov_direct |= set(best["direct"])
        kinds.add(_kind(best["s"]))
        orgs.add(best["s"].get("org") or "")
        # The same place listed by two sources (an HRSA clinic and its First Steps listing): show it once.
        pool = [c for c in pool if c is not best and not _same_place(c["s"], best["s"])]
    # Programs this person is clearly ineligible for that would have met a need, even with no site nearby.
    for n in asked | screened:
        for prog in NEED_PROGRAMS[n]:
            r = res[prog]
            if r["status"] == "not_eligible" and prog not in excluded:
                excluded[prog].update(program=prog, reason=r["note"], rule_ids=r["rule_ids"])
    # Only report exclusions that touch something the person needs.
    relevant = {prog for n in asked | screened for prog in NEED_PROGRAMS[n]}
    for prog in [k for k in excluded if k not in relevant]:
        del excluded[prog]
    return {
        "persona_id": p["persona_id"], "county": p.get("county"), "zip": p.get("zip"),
        "location_precision": home_prec, "transport": p.get("transport"), "travel_limit_km": limit,
        "language": lang, "needs_asked": sorted(asked), "needs_screened": sorted(screened),
        "top": [_out(c, asked) for c in top],
        "excluded": sorted((dict(v) for v in excluded.values()), key=lambda e: (-e["sites"], e["program"])),
        "n_candidates": len(cands),
        # Needs the person asked for (or screened positive on) that no recommended site meets: a data gap to show.
        "unmet_needs": sorted((asked | screened) - {n for c in top for n in c["met"]}),
        "no_eligible_site": sorted(n for n in asked | screened if not any(n in c["met"] for c in cands)),
    }


def _addr_key(s):
    a = re.sub(r"[^a-z0-9 ]", "", (s.get("address") or "").lower())
    a = re.sub(r"\b(suite|ste|unit|apt|bldg|building|floor|fl|room|rm)\b.*$", "", a).strip()
    return (a, (s.get("city") or "").lower()) if a else None


def _same_place(a, b):
    ka, kb = _addr_key(a), _addr_key(b)
    pa, pb = re.sub(r"\D", "", a.get("phone") or ""), re.sub(r"\D", "", b.get("phone") or "")
    return bool(ka and ka == kb) or bool(pa and pa == pb and "statewide" not in a["service_tags"] + b["service_tags"])


def _kind(s):
    if s["programs"]:
        return "prog:" + s["programs"][0]["program_id"]
    return "tag:" + (sorted(s["service_tags"])[0] if s["service_tags"] else "")


def _out(c, asked):
    s = c["s"]
    met = c["met"]
    lead = ("you asked for help with " + ", ".join(m.replace("_", " ") for m in met if m in asked) if set(met) & asked
            else "your answers suggest " + ", ".join(m.replace("_", " ") for m in met if m in c["screened"]) if set(met) & c["screened"]
            else "you qualify for help with " + ", ".join(m.replace("_", " ") for m in met))
    progs = [f"{pid}: {v['status']}" for pid, v in c["statuses"].items()]
    return {
        "service_id": s["id"], "name": s["name"], "org": s["org"], "sector": s["sector"],
        "why": "; ".join([lead] + c["why"]),
        "needs_met": met, "needs_met_directly": list(c["direct"]), "eligibility": c["elig_label"], "programs": progs,
        "distance_km": c["km"], "distance_precision": c["km_precision"],
        "distance_note": (None if c["km"] is None else "same ZIP area" if c["km"] < 0.5 and c["km_precision"] != "exact"
                          else "approximate (site has no map point)" if c["km_precision"] != "exact" else None),
        "modality": s["modality"], "address": ", ".join(x for x in (s["address"], s["city"]) if x) or None,
        "phone": s["phone"], "url": s["url"], "hours": s["hours"], "access_mode": s["access_mode"], "cost": s["cost"],
        "access_badges": list(s.get("access_badges") or []) + [b for b in c["why"] if b.startswith("staff speak")],
        "burden_score": s.get("burden_score"),
        "access_unknown": [k for k, v in (s.get("burden_inputs") or {}).items() if v["value"] == "unknown"],
        "source_url": s["source_url"], "source_name": s["source_name"], "score": c["score"],
    }


def examples_md(recs, ids):
    out = ["# Example site recommendations (synthetic personas, run 3)", "",
           "Generated by `data/services/recommend.py`. Distances are from the middle of the person's ZIP code area.",
           "Excluded programs list the engine's rule ids (see `evals/persona_experiment/v3/SOURCES_RUN3.md` in PR 6).", ""]
    for r in recs:
        if r["persona_id"] not in ids:
            continue
        out += [f"## {r['persona_id']} ({r['county']} County, ZIP {r['zip']}, {r['language']}, travel: {r['transport']})", "",
                f"Asked for: {', '.join(n.replace('_', ' ') for n in r['needs_asked']) or 'nothing'}. "
                f"Screening suggests: {', '.join(n.replace('_', ' ') for n in r['needs_screened']) or 'nothing more'}.", ""]
        for i, t in enumerate(r["top"], 1):
            where = (f"{t['distance_km']} km" + (f" ({t['distance_note']})" if t["distance_note"] else "")) if t["distance_km"] is not None \
                else ("by phone" if t["modality"] == ["phone"] else "distance unknown")
            out.append(f"{i}. **{t['name']}** ({where}). Why: {t['why']}. Contact: {t['phone'] or t['url'] or t['address']}. "
                       f"Source: [{t['source_name']}]({t['source_url']})")
        if r["unmet_needs"]:
            out += ["", f"Not covered by these 3: {', '.join(n.replace('_', ' ') for n in r['unmet_needs'])}"
                    + (f" (no site they qualify for in our data: {', '.join(n.replace('_', ' ') for n in r['no_eligible_site'])})" if r["no_eligible_site"] else "") + "."]
        if r["excluded"]:
            out += ["", "Clearly not eligible (sites hidden):", ""]
            out += [f"- {e['program'].replace('_', ' ')}: {e['reason']} Rules: {', '.join(e['rule_ids'])}."
                    + (f" {e['sites']} nearby sites hidden." if e["sites"] else "") for e in r["excluded"]]
        out.append("")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--personas", type=Path, required=True, help="run 3 personas CSV with program results")
    ap.add_argument("--services", type=Path, default=HERE / "out" / "services.json")
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--examples", default="SYN3-WA-001,SYN3-WA-002,SYN3-WA-053", help="persona ids for EXAMPLES.md")
    ap.add_argument("--today", default="2026-12-04", help="date_sent for the synthetic referral log")
    a = ap.parse_args(argv)
    services = json.loads(a.services.read_text())
    places = Places(services, frozen=True)
    with open(a.personas, newline="", encoding="utf-8") as f:
        personas = [p for p in csv.DictReader(f) if (p.get("persona_id") or "").startswith("SYN")]
    a.out_dir.mkdir(parents=True, exist_ok=True)
    recs = [recommend(p, services, places) for p in personas]
    (a.out_dir / "site_recs.json").write_text(json.dumps(recs, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(a.out_dir / "site_recs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        head = ["persona_id", "county", "zip", "language", "transport", "needs_asked", "needs_screened", "n_candidates"]
        for i in (1, 2, 3):
            head += [f"rec{i}_name", f"rec{i}_why", f"rec{i}_km", f"rec{i}_modality", f"rec{i}_phone", f"rec{i}_source_url"]
        w.writerow(head + ["unmet_needs", "no_eligible_site", "excluded"])
        for r in recs:
            row = [r["persona_id"], r["county"], r["zip"], r["language"], r["transport"], ";".join(r["needs_asked"]),
                   ";".join(r["needs_screened"]), r["n_candidates"]]
            for i in range(3):
                t = r["top"][i] if i < len(r["top"]) else {}
                row += [t.get("name"), t.get("why"), t.get("distance_km"), ";".join(t.get("modality") or []),
                        t.get("phone"), t.get("source_url")]
            row += [";".join(r["unmet_needs"]), ";".join(r["no_eligible_site"])]
            row.append("; ".join(f"{e['program']} ({e['sites']} sites): {e['reason']} [{', '.join(e['rule_ids'])}]"
                                 for e in r["excluded"]))
            w.writerow(row)
    # Synthetic referral log: one 'sent' row per recommendation, follow-up in 7 days. No feedback is invented.
    today = dt.date.fromisoformat(a.today)
    refs = [{"referral_id": f"{r['persona_id']}-{i + 1}", "person_id": r["persona_id"], "service_id": t["service_id"],
             "program_id": (t["programs"][0].split(":")[0] if t["programs"] else None), "date_sent": today.isoformat(),
             "status": "sent", "next_check_date": (today + dt.timedelta(days=7)).isoformat()}
            for r in recs for i, t in enumerate(r["top"])]
    referrals_lib.write_csv(a.out_dir / "referrals_synthetic.csv", refs)
    (a.out_dir / "EXAMPLES.md").write_text(examples_md(recs, a.examples.split(",")), encoding="utf-8")
    n_full = sum(len(r["top"]) == 3 for r in recs)
    print(f"{len(recs)} personas; {n_full} with 3 sites; {sum(len(r['top']) for r in recs)} referrals; out: {a.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
