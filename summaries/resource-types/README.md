# Resource types in the services database

As of 2026-12-06, counted from `data/services/out/services.json` on `main` (commit a0c313b, after data audit round 33, PR 84). Regenerate with `python3 summaries/resource-types/make_list.py`.

The database holds **3,746 services**, each tagged with one or more of **79 resource types** in 10 groups. 59 of them are statewide services, mostly phone or online.

Each type below has its code (as in `data/services/lib/taxonomy.py`), what it means, how many services carry it, how many of those are statewide, and how many have a site within 10 miles of the center of each focus ZIP: 98118 Rainier Valley (567 services in all), 98003 Federal Way (337) and 98948 Toppenish (62). Statewide services are not counted in the ZIP columns but serve all three. A service can have several types, so the counts add up to more than the total.

Distances are straight-line from the ZIP's center to the site (or to its ZIP or city center when the site has no exact location), so a count near the 10-mile edge is approximate.

## Contents

- [Health care](#health-care)
- [Mental health and substance use](#mental-health-and-substance-use)
- [Food](#food)
- [Baby and household goods](#baby-and-household-goods)
- [Child care and early learning](#child-care-and-early-learning)
- [Family support and connection](#family-support-and-connection)
- [Housing and a safe home](#housing-and-a-safe-home)
- [Safety, legal help and documents](#safety-legal-help-and-documents)
- [Money, work and school](#money-work-and-school)
- [Getting around and staying connected](#getting-around-and-staying-connected)
- [Other](#other)
- [Left out on purpose](#left-out-on-purpose)
- [How types map to client needs](#how-types-map-to-client-needs)

## Health care

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Primary care | `primary_care` | Primary medical care | 514 | 0 | 84 | 36 | 5 |
| Community health center | `health_center` | Federally funded community health center (FQHC or look-alike) | 443 | 0 | 87 | 36 | 6 |
| Prenatal care | `prenatal_care` | Prenatal care | 175 | 0 | 31 | 19 | 2 |
| Midwife | `midwife` | Midwifery care | 126 | 0 | 23 | 12 | 0 |
| Family planning | `family_planning` | Birth control and reproductive health care | 102 | 2 | 12 | 12 | 1 |
| Dental care | `dental_care` | Dental care, including Apple Health dental for young children (ABCD) | 92 | 0 | 13 | 10 | 3 |
| Pregnancy testing | `pregnancy_testing` | Pregnancy testing | 89 | 0 | 8 | 6 | 1 |
| Lactation | `lactation` | Lactation / breastfeeding support | 84 | 0 | 6 | 8 | 3 |
| Doula | `doula` | Doula support | 63 | 0 | 18 | 11 | 0 |
| Birth center | `birth_center` | Licensed birth center | 44 | 0 | 5 | 1 | 0 |
| Breast pump | `breast_pump` | Breast pump coverage or loans | 25 | 2 | 3 | 3 | 0 |
| Immunization | `immunization` | Vaccines for children and adults | 25 | 1 | 4 | 9 | 1 |
| Medication help | `medication_help` | Prescription drug discounts or help paying for medicines | 18 | 3 | 2 | 3 | 1 |
| Diabetes education | `diabetes_education` | Diabetes education, support groups or diabetes prevention classes | 6 | 0 | 0 | 1 | 0 |
| Gender-affirming care | `gender_affirming_care` | Gender-affirming hormone therapy (estrogen, testosterone, blockers), only where the organization's own page says it prescribes it | 6 | 0 | 0 | 6 | 0 |
| Quit tobacco line | `tobacco_quitline` | Free coaching and help to quit tobacco or vaping | 2 | 1 | 0 | 0 | 0 |

## Mental health and substance use

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Program for pregnant or postpartum people | `pregnant_postpartum_program` | Program for pregnant/postpartum people | 247 | 0 | 25 | 29 | 3 |
| Peer support | `peer_support` | Peer support / warm line | 94 | 19 | 6 | 4 | 0 |
| Substance use treatment | `substance_use_treatment` | Substance use treatment | 86 | 0 | 6 | 9 | 2 |
| Naloxone (Narcan) | `naloxone` | Free naloxone (Narcan) to reverse an opioid overdose, from the DOH Naloxone Finder; offered only when substance use is mentioned | 57 | 0 | 37 | 14 | 4 |
| Perinatal mental health | `perinatal_mental_health` | Perinatal mood and anxiety support | 28 | 9 | 1 | 0 | 0 |
| Mental health | `mental_health` | Mental health treatment | 24 | 0 | 9 | 1 | 1 |
| Parent-Child Assistance Program (PCAP) | `pcap` | Parent-Child Assistance Program: case management for parents who used alcohol or drugs in pregnancy | 15 | 0 | 1 | 1 | 0 |
| Recovery support | `recovery_support` | Recovery mutual aid helplines and meeting finders (AA, NA, SMART Recovery), offered only when substance use is mentioned | 12 | 1 | 2 | 0 | 0 |
| Pregnancy loss support | `pregnancy_loss_support` | Support after miscarriage, stillbirth or infant death | 4 | 3 | 0 | 0 | 0 |
| Deaf mental health | `deaf_mental_health` | Counseling and mental health care for Deaf and hard of hearing people, in sign language | 1 | 0 | 1 | 1 | 0 |
| Opioid treatment program | `opioid_treatment_program` | Opioid treatment program | 1 | 0 | 1 | 0 | 0 |

## Food

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Food bank | `food_bank` | Food bank or food pantry | 212 | 0 | 34 | 6 | 6 |
| WIC clinic | `wic_clinic` | WIC clinic | 198 | 0 | 22 | 16 | 4 |
| Meal program | `meal_program` | Free hot meals | 39 | 0 | 15 | 3 | 1 |
| Community fridge | `community_fridge` | Free community fridge, take what you need | 9 | 0 | 5 | 0 | 0 |
| Food benefit | `food_benefit` | Extra food money on top of Basic Food/SNAP (e.g. SNAP Produce Match) | 1 | 1 | 0 | 0 | 0 |

## Baby and household goods

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Diaper bank | `diaper_bank` | Diaper bank (diapers, wipes, baby basics) | 51 | 0 | 7 | 4 | 0 |
| Baby supplies | `baby_supplies` | Free baby items (clothing, gear, hygiene) beyond diapers | 28 | 1 | 6 | 0 | 0 |
| Showers and hygiene | `hygiene_center` | Free showers, laundry or hygiene supplies | 26 | 0 | 8 | 3 | 1 |
| Free store | `free_store` | Free store (clothing, household goods) | 19 | 0 | 7 | 1 | 0 |
| Mutual aid group | `mutual_aid` | Volunteer mutual aid group | 15 | 0 | 10 | 0 | 0 |
| Car seat | `car_seat` | Child car seat inspection or free car seats | 8 | 2 | 1 | 2 | 0 |

## Child care and early learning

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| ECEAP state preschool | `eceap` | ECEAP state preschool (ages 3-4) | 468 | 0 | 47 | 61 | 6 |
| Head Start | `head_start` | Head Start preschool | 174 | 0 | 21 | 18 | 2 |
| Early Head Start | `early_head_start` | Early Head Start (pregnancy to age 3) | 106 | 0 | 11 | 4 | 3 |
| Migrant and Seasonal Head Start | `migrant_seasonal_head_start` | Migrant and Seasonal Head Start | 30 | 0 | 0 | 0 | 4 |
| Tribal Head Start (AI/AN) | `aian_head_start` | American Indian and Alaska Native Head Start | 22 | 0 | 0 | 2 | 1 |
| Child care referral line | `child_care_referral` | Child care referral line (helps find care and check subsidy eligibility) | 1 | 1 | 0 | 0 | 0 |
| Child care subsidy help | `child_care_subsidy` | Help applying for the state child care subsidy (Working Connections) | 1 | 1 | 0 | 0 | 0 |

## Family support and connection

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Resource navigation | `resource_navigation` | Helps people find and apply for programs | 326 | 2 | 41 | 31 | 4 |
| Parenting support | `parenting_support` | Parenting help line or classes | 315 | 3 | 73 | 28 | 4 |
| Disability services | `disability_services` | Disability services: independent living centers, Parent to Parent, Deaf and Blind services, DDA intake, disability advocacy | 103 | 9 | 7 | 6 | 3 |
| Social connection | `social_connection` | Groups, meetups and friendly contact for people who feel lonely or isolated (parent groups, peer friendship) | 96 | 9 | 36 | 7 | 0 |
| Caregiver support | `caregiver_support` | Support for unpaid family caregivers: respite, training, counseling, kinship caregiver help | 37 | 0 | 2 | 1 | 0 |
| Pet care | `pet_care` | Free or low-cost pet food, vet care, or help keeping pets safe (pet food banks, DV pet foster) | 15 | 0 | 3 | 0 | 0 |

## Housing and a safe home

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Housing entry point | `coordinated_entry` | Housing coordinated entry access point | 90 | 0 | 7 | 9 | 1 |
| Energy assistance | `energy_assistance` | Help paying heating and electric bills (LIHEAP, SHEAP, utility discounts) | 34 | 0 | 3 | 3 | 1 |
| Weatherization | `weatherization` | Free weatherization: insulation, heating repair or replacement, energy upgrades | 24 | 0 | 2 | 2 | 1 |
| Rent or utility help | `rent_utility_help` | Emergency rent or utility help | 22 | 0 | 7 | 3 | 1 |
| Home repair | `home_repair` | Free or low-cost home repair or home health hazards: mold, pests, leaks, broken stove, critical repairs | 22 | 0 | 3 | 1 | 1 |
| Smoke alarm | `smoke_alarm` | Free smoke or carbon monoxide alarms and installation | 15 | 0 | 1 | 0 | 0 |
| Emergency shelter | `emergency_shelter` | Emergency shelter beds | 13 | 0 | 3 | 0 | 1 |
| Lead hazard | `lead_hazard` | Lead: child blood lead testing, home lead inspection or abatement | 3 | 0 | 1 | 0 | 0 |
| Tenant rights | `tenant_rights` | Free legal help and eviction prevention for renters (eviction defense, repairs, deposits, back-rent help) | 2 | 0 | 2 | 0 | 0 |

## Safety, legal help and documents

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Domestic violence | `domestic_violence` | Domestic violence advocacy, helpline or shelter (location kept confidential) | 73 | 0 | 20 | 7 | 1 |
| ID documents | `id_documents` | Help getting a state ID card or other identity documents | 47 | 3 | 3 | 3 | 0 |
| Sexual assault | `sexual_assault` | Sexual assault advocacy and support | 45 | 0 | 9 | 1 | 2 |
| Legal aid | `legal_aid` | Free or low-cost civil legal help | 35 | 4 | 8 | 4 | 1 |
| Child support | `child_support` | Child support services (opening a case, collecting or paying support) | 15 | 1 | 2 | 1 | 0 |
| Immigration legal | `immigration_legal` | Immigration legal help (consultations, applications, court representation) | 4 | 0 | 2 | 0 | 0 |

## Money, work and school

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Basic Food job training (BFET) | `bfet` | Basic Food Employment & Training provider: school, job training and job search for people on federal Basic Food | 112 | 0 | 26 | 20 | 1 |
| DSHS benefits office | `benefits_office` | State office to apply for cash help and Basic Food | 63 | 0 | 7 | 7 | 1 |
| Adult education | `adult_education` | Adult basic education: GED or high school completion, English classes | 56 | 0 | 8 | 4 | 3 |
| Employment services | `employment_services` | Job search, job training and placement help (WorkSource, vocational rehabilitation) | 23 | 1 | 3 | 2 | 2 |
| Free tax help | `tax_prep` | Free tax preparation and tax credit help (VITA, Working Families Tax Credit) | 17 | 1 | 3 | 2 | 0 |
| Financial counseling | `financial_counseling` | Free financial counseling, budgeting or credit help | 3 | 3 | 0 | 0 | 0 |
| Paid family leave | `paid_leave` | Paid family and medical leave | 1 | 1 | 0 | 0 | 0 |

## Getting around and staying connected

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Apple Health ride broker | `nemt_broker` | Apple Health ride broker | 39 | 0 | 1 | 1 | 1 |
| Rides for daily needs | `rides_general` | Rides for work, shopping and daily needs (not only medical): dial-a-ride, volunteer drivers, community vans | 21 | 0 | 0 | 1 | 2 |
| Transit fare help | `transit_fare_help` | Free or reduced-fare public transit (income-based fare, zero-fare system or free youth fares) | 19 | 1 | 3 | 3 | 0 |
| Low-cost devices or internet | `internet_device` | Low-cost computers, devices or internet service | 4 | 1 | 1 | 1 | 0 |
| Phone or internet discount | `phone_internet_help` | Discounts on phone or internet service | 1 | 1 | 0 | 0 | 0 |

## Other

| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |
|---|---|---|---:|---:|---:|---:|---:|
| Statewide service | `statewide` | Serves the whole state (phone/online) | 59 | 59 | 0 | 0 | 0 |

## Left out on purpose

These kinds of resources are not in the database, by team decision (see `DECISIONS.md` and `docs/data-sources.md`):

- **Private child care centers and preschools.** All 1,892 DCYF licensed child care centers were removed on 2026-12-05, and the `child_care_center` and `infant_care` types are retired. Child care needs are met by Early Head Start, Head Start, ECEAP, the Child Care Aware referral line and Working Connections subsidy help.
- **Free theatre, dance, arts and recreation.** Removed on 2026-12-05 (`free_recreation` is retired). The YMCA of Greater Seattle financial assistance row was kept, as social connection.
- **Crisis pregnancy centers** and groups meeting at them: left out pending a team decision.
- **Tribal programs:** rows only from the tribe's own public page, quoting who they serve (rule changed 2026-12-06 from link-level only). State and other lists of tribal programs are discovery only.
- **Individual providers** (solo midwives or doulas registered as individuals, often at home addresses).
- **WA 211 and directories licensed from it** (terms forbid reuse), and copied reviews from Google, Yelp or Reddit.
- **Recovery meetings** are listed only as helplines and meeting finders, never as individual meetings.

## How types map to client needs

The recommender (`data/services/recommend.py`) matches services to 36 client needs. A need is met by services with one of its types, or by sites tied to an eligible program.

| Need | Met by types | Or by programs |
|---|---|---|
| Food | `community_fridge`, `food_bank`, `food_benefit`, `meal_program` | wic, basic_food |
| Housing | `emergency_shelter`, `rent_utility_help` | housing_coordinated_entry, liheap |
| Health coverage | `health_center`, `resource_navigation` | apple_health_pregnancy, apple_health_kids, first_steps |
| Money | `rent_utility_help` | pregnant_women_assistance, tanf, basic_food, paid_family_leave |
| Child care | `child_care_referral`, `child_care_subsidy`, `early_head_start`, `eceap`, `head_start` | working_connections_child_care, early_head_start |
| Transportation | `rides_general`, `transit_fare_help` | apple_health_rides |
| Baby supplies | `baby_supplies`, `diaper_bank` | diaper_program, wic |
| Utilities | `energy_assistance`, `rent_utility_help` | liheap, lifeline |
| Phone internet | `internet_device` | lifeline |
| Emotional support | `deaf_mental_health`, `peer_support`, `perinatal_mental_health`, `pregnancy_loss_support` | perinatal_support_wa |
| Time off work | — | paid_family_leave |
| Pregnancy and parenting support | `birth_center`, `doula`, `lactation`, `midwife`, `parenting_support`, `pregnant_postpartum_program`, `prenatal_care` | nurse_family_partnership, first_steps, early_head_start |
| Child health | `health_center`, `primary_care` | cyshcn, apple_health_kids |
| Safety | `domestic_violence`, `sexual_assault` | — |
| Disability support | `disability_services` | — |
| Social connection | `social_connection` | — |
| Caregiver support | `caregiver_support` | — |
| Pet care | `pet_care` | — |
| Employment | `bfet`, `employment_services` | — |
| Education | `adult_education`, `bfet` | — |
| Financial strain | `financial_counseling`, `tax_prep` | — |
| Legal help | `immigration_legal`, `legal_aid`, `tenant_rights` | — |
| Clothing household | `free_store` | — |
| Home repair safety | `home_repair`, `lead_hazard`, `smoke_alarm`, `weatherization` | — |
| Medications | `medication_help` | — |
| Dental | `dental_care` | — |
| Family planning | `family_planning` | family_planning_only |
| Quit tobacco | `tobacco_quitline` | — |
| Immunizations | `immunization` | — |
| Child support | `child_support` | — |
| ID documents | `id_documents` | — |
| Car seat | `car_seat` | — |
| Breast pump | `breast_pump` | — |
| Hygiene | `hygiene_center` | — |
| Diabetes | `diabetes_education` | — |
| Substance use support | `naloxone`, `opioid_treatment_program`, `pcap`, `recovery_support`, `substance_use_treatment` | — |
