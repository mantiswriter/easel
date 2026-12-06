"""Intake fields the demo extracts and the navigator confirms.

Field names and value codes are the survey v3 ones (evals/persona_experiment/v3/survey_v3.json, PR 6), plus the
location and fit fields the site recommender reads (zip, county, transport, safety ...). The question text shown
to the navigator is taken from survey_v3.json, so the two can't drift.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data" / "services"))
from lib.taxonomy import COMMUNITIES, DISABILITIES  # noqa: E402  (one list of choices for the form and the recommender)
SURVEY = ROOT / "evals" / "persona_experiment" / "v3" / "survey_v3.json"

YN = [("yes", "Yes"), ("no", "No"), ("not_sure", "Not sure"), ("declined", "Prefer not to answer")]
OFTEN = [("often", "Often true"), ("sometimes", "Sometimes true"), ("never", "Never true"), ("declined", "Prefer not to answer")]

# field -> (label, kind, options). kind: one | many | date | number | ages | text
FIELDS = {
    "language": ("Language", "one", [(x, x) for x in ["English", "Spanish", "Vietnamese", "Russian", "Ukrainian", "Somali",
                                                       "Chinese", "Tagalog", "Marshallese", "Other"]]),
    "help_wanted": ("Asked for help with", "many", [
        ("food", "Food"), ("housing", "A safe place to live"), ("health_coverage", "Health insurance"),
        ("money", "Money for bills"), ("childcare", "Child care"), ("transportation", "Rides to appointments"),
        ("baby_supplies", "Diapers and baby supplies"), ("utilities", "Heat or electric bills"),
        ("phone_internet", "Phone or internet"), ("emotional_support", "Feeling stressed, sad or worried"),
        ("time_off_work", "Time off work for the baby"),
        ("pregnancy_and_parenting_support", "Support during pregnancy or with a new baby"),
        ("child_health", "My child's health needs"), ("disability_support", "Disability support (for me or my child)"),
        ("social_connection", "Feeling lonely or want to meet other parents"),
        ("caregiver_support", "Caring for a family member (caregiver support)"),
        ("pet_care", "Pet food or vet care"),
        ("employment", "Finding a job or job training"),
        ("education", "GED, school or English classes"),
        ("financial_strain", "Trouble paying for basics, budgeting or free tax help"),
        ("legal_help", "Legal help"),
        ("clothing_household", "Clothing or household items"),
        ("medications", "Paying for prescriptions"),
        ("dental", "Dental care"),
        ("family_planning", "Birth control or family planning"),
        ("quit_tobacco", "Quitting smoking or vaping"),
        ("immunizations", "Vaccines"),
        ("child_support", "Child support"),
        ("id_documents", "Getting an ID"),
        ("car_seat", "Car seat"),
        ("breast_pump", "Breast pump"),
        ("hygiene", "Showers, laundry or hygiene products"),
        ("diabetes", "Diabetes help or classes")]),
    # Demo-only: the order of the client's own asked-for needs, most important first (codes from help_wanted, ";"-joined).
    # The navigator asks this; it is never guessed. Used to order the top 3 and to make sure the #1 priority is covered.
    "priority_needs": ("Most important to the client", "rank", None),
    # Demo-only: a narrower kind of help the client named inside a broad help_wanted need. The broad need still
    # decides coverage; this only lets the top 3 prefer a place that offers that exact thing (pipeline.SPECIFIC).
    "specific_help": ("Specific help named", "many", [
        ("prenatal_care", "A prenatal doctor, clinic or midwife"),
        ("lactation", "Breastfeeding or pumping help"),
        ("medical_rides", "Rides to medical appointments")]),
    "pregnancy_status": ("Pregnancy", "one", [("pregnant", "Pregnant now"), ("postpartum", "Had a baby in the last year"),
                                              ("pregnancy_ended_no_birth", "Pregnancy ended, no birth"),
                                              ("not_pregnant", "Not pregnant"), ("not_sure", "Not sure")]),
    "due_date": ("Due date", "date", None),
    "birth_date": ("Baby's birth date", "date", None),
    "expected_babies": ("Babies expected", "one", [("1", "One"), ("2", "Twins or more"), ("not_sure", "Not sure")]),
    "adults_in_household": ("Adults sharing money or food (incl. client)", "number", None),
    "children_ages": ("Children's ages (not the baby on the way)", "ages", None),
    "household_income_monthly": ("Household income, $/month before tax (all sources)", "number", None),
    "hvs_worried_food": ("Worried food would run out (12 mo)", "one", OFTEN),
    "hvs_food_ran_out": ("Food ran out, no money for more (12 mo)", "one", OFTEN),
    "housing_status": ("Where staying now", "one", [("stable", "Own place, stable"), ("at_risk", "Own place, may lose it"),
                                                    ("doubled_up", "Staying with others"), ("shelter", "Shelter"),
                                                    ("hotel_motel", "Hotel or motel"), ("no_steady_place", "No steady place"),
                                                    ("declined", "Prefer not to answer")]),
    "current_benefits": ("Gets now", "many", [("medicaid", "Apple Health"), ("snap", "Basic Food (EBT)"), ("wic", "WIC"),
                                              ("tanf", "TANF cash"), ("ssi", "SSI"), ("housing_assistance", "Public housing / Section 8")]),
    "insurance": ("Health insurance", "one", [("medicaid", "Apple Health"), ("private", "Job or self-bought"), ("other", "Other"),
                                              ("none", "None"), ("not_sure", "Not sure")]),
    "employment": ("Work or school", "one", [("full_time", "Full time"), ("part_time", "Part time"),
                                             ("multiple_jobs", "More than one job"), ("self_employed", "Self-employed"),
                                             ("student", "In school"), ("not_working", "Not working")]),
    "child_special_health_needs": ("Child with extra health needs", "one", YN),
    "breastfeeding": ("Breastfeeding", "one", YN),
    "first_pregnancy": ("First baby", "one", [("TRUE", "Yes"), ("FALSE", "No")]),
    "risk_factors": ("Health flags", "many", [("hypertension", "High blood pressure"), ("diabetes", "Diabetes"),
                                              ("gestational_diabetes", "Gestational diabetes"),
                                              ("high_risk_pregnancy", "High-risk pregnancy"),
                                              ("perinatal_mental_health", "Depressed or anxious"),
                                              ("substance_use", "Alcohol or drugs"),
                                              ("intimate_partner_violence", "Not safe at home")]),
    "age": ("Age", "number", None),
    "minor_lives_with_parents": ("Lives with a parent (if under 18)", "one", YN),
    "immigration_status": ("Immigration status (optional)", "one", [
        ("us_citizen", "U.S. citizen"), ("lpr_5yr_plus", "Green card 5+ years"), ("lpr_under_5yr", "Green card under 5 years"),
        ("refugee_asylee", "Refugee or asylee"), ("other_lawfully_present", "Other lawful status"), ("daca", "DACA"),
        ("undocumented", "Undocumented"), ("declined", "Prefer not to answer")]),
    "zip": ("ZIP code", "text", None),
    "county": ("County", "text", None),
    "transport": ("Transportation", "one", [("car", "Car"), ("public_transit", "Transit (bus or train)"),
                                            ("none", "None")]),
    "lgbtq_affirming": ("LGBTQ+ affirming place", "one", [("required", "Must have"), ("preferred", "Would like"),
                                                          ("no_preference", "No preference")]),
    "community": ("Services for a specific community (optional)", "many",
                  [(k, lab) for k, (lab, _) in COMMUNITIES.items()] + [("declined", "Prefer not to answer")]),
    "disability": ("Disability or neurodivergence (optional)", "many",
                   [(k, lab) for k, lab in DISABILITIES.items()] + [("none", "No"), ("declined", "Prefer not to answer")]),
    "contact_preference": ("Easiest way to reach services (optional)", "many",
                           [("call", "Phone call"), ("text_or_online", "Text, email or online"), ("in_person", "In person")]),
    "safety": ("Safety needs", "many", [("confidential_address", "Confidential address"), ("women_only_staff", "Women staff")]),
}
EXTRA_QUESTIONS = {"priority_needs": "Of the things you asked for help with, which matters most to you right now? What comes next?"}
SENSITIVE = {"community", "disability", "immigration_status", "risk_factors", "household_income_monthly", "housing_status"}


def catalog():
    """Field list for the UI, with the survey v3 question text."""
    texts = {}
    survey = json.loads(SURVEY.read_text())
    for s in survey["sections"]:
        for q in s.get("questions", []):
            if q.get("field"):
                texts[q["field"]] = q.get("text", "")
    texts.update(EXTRA_QUESTIONS)
    return [{"field": f, "label": lab, "kind": kind, "options": [{"value": v, "label": l} for v, l in (opts or [])],
             "question": texts.get(f, ""), "sensitive": f in SENSITIVE} for f, (lab, kind, opts) in FIELDS.items()]
