"""Controlled vocabularies: service tags and program IDs.

Program IDs match the engine program keys used in the persona experiment (PR 6).
Add a tag here before a source uses it; the validator rejects unknown tags/programs.
"""

PROGRAM_IDS = {
    "apple_health_pregnancy", "apple_health_kids", "wic", "basic_food", "paid_family_leave",
    "first_steps", "pregnant_women_assistance", "tanf", "lifeline", "liheap",
    "early_head_start", "nurse_family_partnership", "perinatal_support_wa", "diaper_program",
    "working_connections_child_care", "apple_health_rides", "housing_coordinated_entry", "cyshcn",
    "family_planning_only",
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
    "child_care_referral": "Child care referral line (helps find care and check subsidy eligibility)",
    "child_care_subsidy": "Help applying for the state child care subsidy (Working Connections)",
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
    "disability_services": "Disability services: independent living centers, Parent to Parent, Deaf and Blind services, DDA intake, disability advocacy",
    # round 6: everyday needs beyond pregnancy programs
    "social_connection": "Groups, meetups and friendly contact for people who feel lonely or isolated (parent groups, peer friendship)",
    "caregiver_support": "Support for unpaid family caregivers: respite, training, counseling, kinship caregiver help",
    "pet_care": "Free or low-cost pet food, vet care, or help keeping pets safe (pet food banks, DV pet foster)",
    "employment_services": "Job search, job training and placement help (WorkSource, vocational rehabilitation)",
    "bfet": "Basic Food Employment & Training provider: school, job training and job search for people on federal Basic Food",
    "adult_education": "Adult basic education: GED or high school completion, English classes",
    "tax_prep": "Free tax preparation and tax credit help (VITA, Working Families Tax Credit)",
    "financial_counseling": "Free financial counseling, budgeting or credit help",
    "home_repair": "Free or low-cost home repair or home health hazards: mold, pests, leaks, broken stove, critical repairs",
    "weatherization": "Free weatherization: insulation, heating repair or replacement, energy upgrades",
    "lead_hazard": "Lead: child blood lead testing, home lead inspection or abatement",
    "smoke_alarm": "Free smoke or carbon monoxide alarms and installation",
    # round 7: health and paperwork
    "medication_help": "Prescription drug discounts or help paying for medicines",
    "tobacco_quitline": "Free coaching and help to quit tobacco or vaping",
    "dental_care": "Dental care, including Apple Health dental for young children (ABCD)",
    "immunization": "Vaccines for children and adults",
    "child_support": "Child support services (opening a case, collecting or paying support)",
    "id_documents": "Help getting a state ID card or other identity documents",
    "car_seat": "Child car seat inspection or free car seats",
    "breast_pump": "Breast pump coverage or loans",
    "pregnancy_loss_support": "Support after miscarriage, stillbirth or infant death",
    # round 8
    "pcap": "Parent-Child Assistance Program: case management for parents who used alcohol or drugs in pregnancy",
    "deaf_mental_health": "Counseling and mental health care for Deaf and hard of hearing people, in sign language",
    "hygiene_center": "Free showers, laundry or hygiene supplies",
    "internet_device": "Low-cost computers, devices or internet service",
    "food_benefit": "Extra food money on top of Basic Food/SNAP (e.g. SNAP Produce Match)",
    "immigration_legal": "Immigration legal help (consultations, applications, court representation)",
    "diabetes_education": "Diabetes education, support groups or diabetes prevention classes",
    "recovery_support": "Recovery mutual aid helplines and meeting finders (AA, NA, SMART Recovery), offered only when substance use is mentioned",
    "tenant_rights": "Free legal help and eviction prevention for renters (eviction defense, repairs, deposits, back-rent help)",
    "rides_general": "Rides for work, shopping and daily needs (not only medical): dial-a-ride, volunteer drivers, community vans",
    # round 22
    "naloxone": "Free naloxone (Narcan) to reverse an opioid overdose, from the DOH Naloxone Finder; offered only when substance use is mentioned",
    "gender_affirming_care": "Gender-affirming hormone therapy (estrogen, testosterone, blockers), only where the organization's own page says it prescribes it",
    # misc
    "statewide": "Serves the whole state (phone/online)",
}

# Who operates a service. Rows from government directories leave this null because those lists mix
# public agencies, nonprofits and private businesses.
SECTORS = {
    "nonprofit": "Nonprofit organization (501(c)(3) or similar)",
    "mutual_aid": "Volunteer mutual aid group (may be informal or a 501(c)(4))",
    "government": "Public agency",
    "tribal": "Tribal government or tribal organization (row only from the tribe's own public page)",
}

MODALITIES = {"in_person": "Go to a site", "phone": "Call or text", "virtual": "Online or video",
              "home_visit": "Staff come to the home"}
FIT_TAGS = {"lgbtq_affirming": "The organization says it focuses on or affirms LGBTQ+ people",
            "culturally_specific": "Serves a named cultural or language community (see culturally_specific_for)",
            "faith_based": "Run by a faith community and says faith is part of the service"}
ACCESS_MODES = {"walk_in": "No appointment needed", "appointment": "Appointment needed",
                "walk_in_or_appointment": "Either", "referral_only": "Families are referred by a partner agency"}
COSTS = {"free": "No cost to the client", "sliding_scale": "Fees based on income; nobody turned away for inability to pay"}

# Optional intake question `community` ("Would you like services for a specific community?"), any number
# or skip. Ranking only: never eligibility, never inferred from language, name, immigration answer or anything else.
# code: (label, parent). Naming a narrow group also matches sites for its parent group (and for communities of color
# when it is one); naming only the broad group does not match a site for one narrow group.
COMMUNITIES = {
    "black": ("Black or African American", None),
    "african": ("African immigrant or refugee", None),
    "ethiopian": ("Ethiopian", "african"),
    "eritrean": ("Eritrean", "african"),
    "somali": ("Somali", "african"),
    "latino": ("Latino/a/x or Hispanic", None),
    "indigenous_latin_american": ("Indigenous from Mexico or Central America (e.g. Mam, Mixteco)", "latino"),
    "american_indian_alaska_native": ("American Indian or Alaska Native", None),
    "asian": ("Asian or Asian American", None),
    "chinese": ("Chinese", "asian"),
    "filipino": ("Filipino/a/x", "asian"),
    "korean": ("Korean", "asian"),
    "vietnamese": ("Vietnamese", "asian"),
    "south_asian": ("South Asian (e.g. Punjabi)", "asian"),
    "pacific_islander": ("Native Hawaiian or Pacific Islander", None),
    "marshallese": ("Marshallese", "pacific_islander"),
    "middle_eastern_north_african": ("Middle Eastern or North African", None),
    "afghan": ("Afghan", None),
    "immigrant_refugee": ("Immigrant or refugee (any country)", None),
    "deaf": ("Deaf or hard of hearing", None),
}
# Groups a site "for communities of color" (code "poc") serves.
POC_GROUPS = {"black", "african", "latino", "american_indian_alaska_native", "asian", "pacific_islander",
              "middle_eastern_north_african", "afghan"}
# Service records keep the community in the source's own words (culturally_specific_for, quote checked verbatim).
# Each exact wording maps to codes here; tests fail if a wording in out/services.json is not mapped.
COMMUNITY_OF_SOURCE_TEXT = {
    "American Indian and Alaska Native": {"american_indian_alaska_native"},
    "Latino/a community": {"latino"}, "Latinx communities": {"latino"},
    "Asian": {"asian"}, "Native Hawaiian/Pacific Islander": {"pacific_islander"},
    "BIPOC families": {"poc"}, "mothers of color": {"poc"},
    "African American families": {"black"}, "Black and African American families": {"black"}, "Black mothers": {"black"}, "Black and trans communities": {"black"},
    "immigrants who speak Cantonese, Mandarin, Russian, Vietnamese, Ukrainian, Spanish": {"immigrant_refugee"},
    "refugees": {"immigrant_refugee"}, "immigrants": {"immigrant_refugee"},
    "Afghan immigrants and refugees": {"afghan", "immigrant_refugee"}, "Afghan families": {"afghan"},
    "Filipinx community": {"filipino"},
    "Korean and Korean American families": {"korean"},
    "Ethiopian community": {"ethiopian"},
    "people who are Deaf, hard of hearing or have speech/language differences": {"deaf"},
    "people who are Deaf, DeafBlind or hard of hearing": {"deaf"},
    "Indigenous and Latinx farmworker families": {"indigenous_latin_american", "latino"},
    "Latinx survivors": {"latino"},
    "East African Refugees and Immigrants": {"african", "immigrant_refugee"},
    "Ethiopian and East African community": {"ethiopian", "african"},
    "Pacific Islanders": {"pacific_islander"},
    # Round 14 wording: Postpartum Support International online groups.
    "Asian, South Asian, Pacific Islander, or Asian American": {"asian", "south_asian", "pacific_islander"},
    "Black or African-American": {"black"}, "Latina, Latinx, or Latino": {"latino"},
}


def expand_communities(codes):
    """The person's codes plus each parent group, plus "poc" when any of them is a community of color."""
    out = set()
    for c in codes:
        while c in COMMUNITIES:
            out.add(c)
            c = COMMUNITIES[c][1]
    if out & POC_GROUPS:
        out.add("poc")
    return out


# Optional intake question `disability` ("Do you have a disability, or are you neurodivergent? Optional."), any number
# or skip. Like `community` it only ranks: never eligibility, never inferred. Sites keep the disabilities they serve in
# attributes["disabilities_served"], in the source's own words (the DOH Disability Organizations list or the org's
# page); each wording maps to codes here ("any" = all disabilities). Tests fail if a wording in the data is unmapped.
DISABILITIES = {
    "autistic": "Autistic or neurodivergent (e.g. ADHD)",
    "deaf": "Deaf, hard of hearing or DeafBlind",
    "blind_low_vision": "Blind or low vision",
    "physical": "Physical or mobility disability",
    "intellectual_developmental": "Intellectual or developmental disability",
    "mental_health": "Mental health condition",
    "brain_injury": "Brain injury",
    "chronic_illness": "Chronic illness or chronic pain",
    "other": "Another disability",
}
DISABILITY_OF_SOURCE_TEXT = {
    "All Disabilities": {"any"}, "people with disabilities": {"any"}, "persons with disabilities": {"any"},
    "Autism Spectrum Disorders": {"autistic"}, "ADHD": {"autistic"},
    # A DeafBlind person picks both deaf and blind_low_vision; a Deaf center listing DeafBlind is still a Deaf service.
    "D/deaf": {"deaf"}, "DeafBlind": {"deaf"}, "Deafened": {"deaf"}, "Hard of Hearing": {"deaf"},
    "Blind, Deaf-Blind or Low Vision": {"blind_low_vision"},
    "Developmental": {"intellectual_developmental"}, "Intellectual": {"intellectual_developmental"},
    "developmental disability": {"intellectual_developmental"}, "developmental disabilities": {"intellectual_developmental"},
    "Fetal Alcohol Spectrum Disorder": {"intellectual_developmental"},
    "Anxiety Disorders": {"mental_health"}, "Mood Disorders": {"mental_health"}, "Emotional": {"mental_health"},
    "Behavioral": {"mental_health"},
    "Head Injury": {"brain_injury"},
    # Round 23 wording: NAMI affiliates, DSHS Office of the Deaf and Hard of Hearing, NAMI SW WA autism group.
    "mental health conditions": {"mental_health"}, "Autism": {"autistic"},
    "Deaf": {"deaf"}, "Late Deafened": {"deaf"}, "DeafDisabled": {"deaf"}, "speech disabilities": {"other"},
    # Round 6 wording: autism centers, adult life programs for IDD.
    "autism spectrum disorder": {"autistic"}, "autistic individuals": {"autistic"},
    "intellectual and/or developmental disabilities": {"intellectual_developmental"},
    "intellectual and developmental disabilities (IDD)": {"intellectual_developmental"},
    # Round 14 wording: Postpartum Support International online groups.
    "Autistic Moms and Birthing People": {"autistic"},
}


def site_disabilities(attrs):
    """Codes for the disabilities a site serves, from its source wording (empty = not a disability-specific site)."""
    out = set()
    for w in (attrs or {}).get("disabilities_served") or []:
        out |= DISABILITY_OF_SOURCE_TEXT.get(w, set())
    return out

# Tags we no longer allow on any row, with the reason. validate() reports them as errors.
RETIRED_TAGS = {
    "child_care_center": "private licensed child care centers are not listed (team decision 2026-12-05); "
                         "child care rows are only free or public programs (Head Start, Early Head Start, ECEAP, "
                         "subsidy help, referral lines)",
    "infant_care": "went with licensed child care centers (team decision 2026-12-05)",
    "free_recreation": "free theatre, dance, arts and recreation are not listed (Isaac, 2026-12-05)",
}
