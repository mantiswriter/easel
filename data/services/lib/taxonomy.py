"""Controlled vocabularies: service tags and program IDs.

Program IDs match the engine program keys used in the persona experiment (PR 6).
Add a tag here before a source uses it; the validator rejects unknown tags/programs.
"""

PROGRAM_IDS = {
    "apple_health_pregnancy", "apple_health_kids", "wic", "basic_food", "paid_family_leave",
    "first_steps", "pregnant_women_assistance", "tanf", "lifeline", "liheap",
    "early_head_start", "nurse_family_partnership", "perinatal_support_wa", "diaper_program",
    "working_connections_child_care", "apple_health_rides", "housing_coordinated_entry", "cyshcn",
}

# How a service location relates to a program. Shown to users, so keep it plain.
PROGRAM_RELATIONS = {
    "delivers": "This location runs or delivers the program.",
    "enrollment_help": "Staff here can usually help people apply.",
    "ask_about_subsidy": "Licensed provider; ask if they take the subsidy and have openings.",
    "refers": "Point of contact or referral for the program in this area.",
}

SERVICE_TAGS = {
    # health care
    "health_center": "Federally funded community health center (FQHC or look-alike)",
    "primary_care": "Primary medical care",
    "prenatal_care": "Prenatal care",
    "birth_center": "Licensed birth center",
    "midwife": "Midwifery care",
    "doula": "Doula support",
    "lactation": "Lactation / breastfeeding support",
    # behavioral health
    "substance_use_treatment": "Substance use treatment",
    "mental_health": "Mental health treatment",
    "opioid_treatment_program": "Opioid treatment program",
    "pregnant_postpartum_program": "Program for pregnant/postpartum people",
    "perinatal_mental_health": "Perinatal mood and anxiety support",
    "peer_support": "Peer support / warm line",
    # nutrition
    "wic_clinic": "WIC clinic",
    # early learning / child care
    "early_head_start": "Early Head Start (pregnancy to age 3)",
    "head_start": "Head Start preschool",
    "migrant_seasonal_head_start": "Migrant and Seasonal Head Start",
    "aian_head_start": "American Indian and Alaska Native Head Start",
    "child_care_center": "Licensed child care center",
    "infant_care": "Accepts infants (under 12 months)",
    "eceap": "ECEAP state preschool (ages 3-4)",
    # housing / transport
    "coordinated_entry": "Housing coordinated entry access point",
    "nemt_broker": "Apple Health ride broker",
    # misc
    "statewide": "Serves the whole state (phone/online)",
}
