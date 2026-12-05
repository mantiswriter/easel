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
    "transit_fare_help": "Free or reduced-fare public transit (income-based fare, zero-fare system or free youth fares)",
    # reproductive health
    "family_planning": "Birth control and reproductive health care",
    "pregnancy_testing": "Pregnancy testing",
    # food and basic needs (nonprofit / mutual aid)
    "food_bank": "Food bank or food pantry",
    "community_fridge": "Free community fridge, take what you need",
    "meal_program": "Free hot meals",
    "diaper_bank": "Diaper bank (diapers, wipes, baby basics)",
    "mutual_aid": "Volunteer mutual aid group",
    "free_store": "Free store (clothing, household goods)",
    "baby_supplies": "Free baby items (clothing, gear, hygiene) beyond diapers",
    "emergency_shelter": "Emergency shelter beds",
    "domestic_violence": "Domestic violence advocacy, helpline or shelter (location kept confidential)",
    "sexual_assault": "Sexual assault advocacy and support",
    "legal_aid": "Free or low-cost civil legal help",
    "rent_utility_help": "Emergency rent or utility help",
    "energy_assistance": "Help paying heating and electric bills (LIHEAP, SHEAP, utility discounts)",
    "benefits_office": "State office to apply for cash help and Basic Food",
    "paid_leave": "Paid family and medical leave",
    "phone_internet_help": "Discounts on phone or internet service",
    # family support / navigation
    "parenting_support": "Parenting help line or classes",
    "resource_navigation": "Helps people find and apply for programs",
    # misc
    "statewide": "Serves the whole state (phone/online)",
}

# Who operates a service. Rows from government directories leave this null because those lists mix
# public agencies, nonprofits and private businesses.
SECTORS = {
    "nonprofit": "Nonprofit organization (501(c)(3) or similar)",
    "mutual_aid": "Volunteer mutual aid group (may be informal or a 501(c)(4))",
    "government": "Public agency",
    "tribal": "Tribal government or tribal organization (link-level only)",
}

MODALITIES = {"in_person": "Go to a site", "phone": "Call or text", "virtual": "Online or video",
              "home_visit": "Staff come to the home"}
FIT_TAGS = {"lgbtq_affirming": "The organization says it focuses on or affirms LGBTQ+ people",
            "culturally_specific": "Serves a named cultural or language community (see culturally_specific_for)",
            "faith_based": "Run by a faith community and says faith is part of the service"}
ACCESS_MODES = {"walk_in": "No appointment needed", "appointment": "Appointment needed",
                "walk_in_or_appointment": "Either", "referral_only": "Families are referred by a partner agency"}
COSTS = {"free": "No cost to the client", "sliding_scale": "Fees based on income; nobody turned away for inability to pay"}
