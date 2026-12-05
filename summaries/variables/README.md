# Variables in the navigator: services database and intake form

As of 2026-12-05.

There are two sets of variables. The **intake form** describes the client and drives eligibility. The **services database** describes places to send them. Field names below are the exact codes in the repo (`docs/intake-fields.md`, `data/services/lib/schema.py`), so they can be matched against a form or an EHR export.

## How pregnancy status is captured

Intake asks for a **status plus one date**. It does not ask for gestational week or trimester; the engine works those out from the date.

| Situation | Field | What is asked | Stored as |
| --- | --- | --- | --- |
| All clients | `pregnancy_status` | "Are you pregnant now, or have you been pregnant in the last year?" | `pregnant`, `postpartum` (had a baby in the last year), `pregnancy_ended_no_birth`, `not_pregnant`, `not_sure`, `declined` |
| Pregnant | `due_date` | "When is your baby due? A month is fine." | ISO date (YYYY-MM-DD), or `not_sure` / `declined` |
| Postpartum | `birth_date` | "What is your baby's birth date?" | ISO date, or `declined` |
| Pregnancy ended without a birth | `pregnancy_end_date` | "About when did your pregnancy end? A month is fine." | ISO date, or `declined` |
| Pregnant, only if it changes a result | `expected_babies` | One baby, or twins or more | `one`, `twins_or_more`, `not_sure` |
| Only if it changes a result | `first_pregnancy` | "Is this your first baby?" | yes / no |

- **Gestational week is derived:** weeks pregnant = 40 minus the weeks left until the due date. It is used for deadlines such as Nurse-Family Partnership, which enrolls by week 28.
- **Postpartum timing is derived** from `birth_date` (days since birth), for programs that last through the baby's first year, such as Apple Health's 12 months of postpartum coverage.
- **No EHR fields yet.** Nothing in the repo reads gestational age, LMP or EDD from an EHR. If the EHR stores EDD or gestational age, either converts to `due_date` (EDD is the due date; gestational age plus today's date gives it). An EHR delivery date maps to `birth_date`.
- Unknown or declined answers are treated as missing information, never as "no".

## Intake form fields

Every field is optional, and almost all accept `declined`. Eligibility fields change which programs a client qualifies for. Ranking fields only change the order of services shown. "PR 29" and "PR 33" mark fields in open pull requests that are not on main yet.

### Eligibility fields

| Field | Meaning | Type | Allowed values |
| --- | --- | --- | --- |
| `pregnancy_status` | Pregnant now or in the last year | one choice | pregnant, postpartum, pregnancy_ended_no_birth, not_pregnant, not_sure |
| `due_date` | Baby's due date (if pregnant) | date | YYYY-MM-DD; a month is fine |
| `birth_date` | Baby's birth date (if postpartum) | date | YYYY-MM-DD |
| `pregnancy_end_date` | When a pregnancy ended without a birth | date | YYYY-MM-DD |
| `expected_babies` | One baby or more | one choice | one, twins_or_more, not_sure |
| `first_pregnancy` | First baby | yes/no | true, false |
| `age` | Client's age | number | years |
| `minor_lives_with_parents` | Under 18 and lives with a parent | one choice | yes, no |
| `adults_in_household` | Adults who share money or food, client included | number | count |
| `children_ages` | Ages of children in the home (not the baby on the way) | list of numbers | years, or none, not_sure |
| `household_size` | Everyone in the household, unborn baby included | number | derived if blank: adults + children + babies expected |
| `state`, `county`, `zip` | Where the client lives | text | WA county name; 5-digit ZIP |
| `income_earned_monthly` | Household wages before tax | number | US dollars per month, or not_sure |
| `income_other_monthly` | Other household income | number | US dollars per month, or none, not_sure |
| `household_income_monthly` | Total household income before tax | number | derived if blank: earned + other |
| `insurance` | Client's health insurance | one choice | none, medicaid (Apple Health), private, other |
| `infant_insurance` | Baby's insurance (postpartum) | one choice | apple_health, other, none, not_sure |
| `immigration_status` | Optional; only matters for Basic Food and cash help | one choice | us_citizen, lpr_5yr_plus, lpr_under_5yr, refugee_asylee, other_lawfully_present, daca, undocumented, prefer_not_to_say |
| `current_benefits` | Benefits received now | list | apple_health, basic_food, wic, tanf, ssi, public_housing, none |
| `employment` | Work or school | one choice | full_time, part_time, multiple_jobs, self_employed, in_school, not_working |
| `hours_worked_last_12mo` | Paid hours in the last year (paid leave) | number | hours, or not_sure |
| `pfml_self_employed_opt_in` | Self-employed and opted in to Paid Leave | one choice | yes, no, not_sure |
| `housing_status` | Where the client is staying | one choice | stable, at_risk, doubled_up, shelter, hotel_motel, no_steady_place |
| `child_special_health_needs` | A child with extra health needs | one choice | yes, no, not_sure |
| `breastfeeding` | Breastfeeding (postpartum) | one choice | yes, no, not_sure |

### Ranking fields (order of results only)

| Field | Meaning | Type | Allowed values |
| --- | --- | --- | --- |
| `help_wanted` | What the client wants help with; asked first | list | food, housing, health_insurance, bills, child_care, rides, baby_supplies, utilities, phone_internet, emotional_support, time_off_work, pregnancy_baby_support, child_health_needs. PR 29 adds disability_support. PR 33 adds home_repair_safety, legal_help, employment, social_connection, caregiver_support, pet_care, none_right_now |
| `hvs_worried_food`, `hvs_food_ran_out` | Hunger Vital Sign food screen, last 12 months | one choice each | often, sometimes, never |
| `transport_barrier` | No ride to a doctor visit or medicine, last 12 months | one choice | yes, no |
| `risk_factors` | Health flags | list | high_blood_pressure, diabetes, high_risk_pregnancy, depression_anxiety, substance_use |
| `language`, `transport`, `religion`, `lgbtq_affirming`, `diet`, `safety` | Fit preferences | varies | e.g. lgbtq_affirming: required, preferred, no_preference |
| `community` (PR 29) | "Would you like services for a specific community?" Never inferred | list | black, african, ethiopian, eritrean, somali, latino, indigenous_latin_american, american_indian_alaska_native, asian, chinese, filipino, korean, vietnamese, south_asian, pacific_islander, marshallese, middle_eastern_north_african, afghan, immigrant_refugee, deaf |
| `disability` (PR 29) | "Do you have a disability, or are you neurodivergent?" | list | autistic, deaf, blind_low_vision, physical, intellectual_developmental, mental_health, brain_injury, chronic_illness, other, none |
| `contact_preference` (PR 29) | Easiest way to reach a service | list | call, text_or_online, in_person |
| `transport_barrier_daily` (PR 33) | No ride to work, school or errands, last 12 months | one choice | yes, no |
| `financial_strain` (PR 33) | How hard it is to pay for basics (AHC screener item) | one choice | very_hard, somewhat_hard, not_hard |
| `rent_late_12mo` (PR 33) | Could not pay rent or mortgage on time, last 12 months | one choice | yes, no, not_applicable |
| `home_problems` (PR 33) | Problems in the home (AHC screener item) | list | pests, mold, lead, no_heat, stove, smoke_alarm, water_leaks, none |
| `followup_preference` (PR 33) | How the client wants follow-up | one choice | navigator_call, text, client_calls, self_serve_online |

The web demo form (`web/demo/fields.py`) uses a few different codes for the same answers (for example `snap` for Basic Food, `medicaid` for Apple Health, and its own `help_wanted` codes). Match against the table above, which is the shared contract.

## Services database columns

One row per service location or line: 4,584 rows on main. "% filled" is counted from `data/services/out/services.json` on main (build of 2026-12-05). A blank means unknown, never "no". About half the rows are child care centers, whose source has no phones or hours, which pulls some percentages down.

### What and who runs it

| Column | Meaning | Allowed values | % filled |
| --- | --- | --- | --- |
| `id` | Unique id: source plus the source's own id | text | 100% |
| `name` | Name of the site or program | text | 100% |
| `org` | Organization that runs it | text | 86% |
| `sector` | Who operates it (blank for government directories that mix operators) | nonprofit, government, mutual_aid, tribal | 5% |
| `service_tags` | What it offers | 45 tags, e.g. child_care_center, health_center, wic_clinic, prenatal_care, midwife, doula, lactation, food_bank, diaper_bank, domestic_violence, coordinated_entry, benefits_office, resource_navigation (full list in `data/services/lib/taxonomy.py`) | 100% |
| `programs` | Programs it delivers or helps with, and how | program: apple_health_pregnancy, apple_health_kids, wic, basic_food, paid_family_leave, first_steps, pregnant_women_assistance, tanf, lifeline, liheap, early_head_start, nurse_family_partnership, perinatal_support_wa, diaper_program, working_connections_child_care, apple_health_rides, housing_coordinated_entry, cyshcn. Relation: delivers, enrollment_help, ask_about_subsidy, refers | 67% |

### Where and how to reach it

| Column | Meaning | Allowed values | % filled |
| --- | --- | --- | --- |
| `address`, `city`, `zip` | Street address | text; ZIP 98xxx or 99xxx | 93%, 95%, 91% |
| `state` | State | WA | 100% |
| `county` | County it sits in | one of 39 WA counties | 98% |
| `county_inferred` | County was worked out from the ZIP | true, false | 100% (449 true) |
| `service_area` | Counties served when not just its own (phone lines, county programs) | WA counties, or statewide | 19% |
| `lat`, `lon` | Map coordinates | decimal degrees | 64% |
| `phone` | Phone number | text | 57% (96% outside child care) |
| `url` | Website | https link | 81% |
| `modality` | How people get the service | in_person, phone, virtual, home_visit | 98% |
| `hours` | Opening hours as published | text | 14% (4% are real opening times; HRSA gives only hours per week) |
| `review_links` | Search links to Google Maps, Yelp, Reddit reviews (links only, no review text) | links | 100% |

### Who can use it and what it costs

| Column | Meaning | Allowed values | % filled |
| --- | --- | --- | --- |
| `eligibility_notes` | Who it serves, from the source or a program rule | text | 27% |
| `eligibility_requirements` | Eligibility rules in the organization's own words, with a checked quote | text | 5% |
| `populations_served` | Groups it says it serves, in its own words | list of text | 1% |
| `cost` | What it costs | free, sliding_scale | 19% |
| `accepts_apple_health` | Takes Apple Health (Medicaid) | yes | 5% |
| `access_mode` | Appointment needed or not | walk_in, appointment, walk_in_or_appointment, referral_only | 1% |
| `id_required` | ID needed | yes, no | 1% |
| `waitlist_status` | Waitlist or closed intake | waitlist, closed | under 1% |
| `transit_access` | Near public transit | not filled yet | 0% |
| `languages` | Languages offered | list, e.g. Spanish, Sign language, Russian, Marshallese | 3% |
| `fit_tags` | Identity fit, only when the organization says so | lgbtq_affirming, culturally_specific, faith_based | 1% |
| `culturally_specific_for` | Community it is built for, in its own words | list of text | under 1% |
| `access_badges` | Plain-language badges shown to clients, built from the fields above | Free or sliding fee, Can start by phone, Evening or weekend hours, Walk-in no appointment, No ID needed | 25% |
| `burden_score`, `burden_inputs` | How hard it is likely to be to get help, from the access fields above | number, and which fields it used | 100% |

### Where each row came from

| Column | Meaning | Allowed values | % filled |
| --- | --- | --- | --- |
| `source_id`, `source_name`, `source_publisher` | Which dataset or page it came from | 22 sources, e.g. hrsa_health_centers, doh_wic_clinics, curated | 100% |
| `source_url`, `source_record_id` | Link to the source and its own id | text | 100%, 79% |
| `retrieved_at`, `source_updated_at` | When we read it, and when the source last changed it | ISO date-time | 100%, 23% |
| `license` | Reuse terms | text | 100% |
| `access_basis` | Which source or rule each access field came from | text | 93% |
| `evidence` | Each fact's verbatim quote, URL and check result | object | 9% |
| `attributes` | Source-specific extras, e.g. child care capacity and ages, Head Start slots, NPI numbers, crisis hotline | object | 95% |
| `community_feedback` | Navigator notes from referrals (synthetic only; real ones stay out of git) | text | 0% |

PR 29 adds no new columns. It adds 42 rows and `attributes.disabilities_served` (which disabilities a site serves, in the source's words).

Sources: [`docs/intake-fields.md`](../../docs/intake-fields.md), [`survey_v3.json`](../../evals/persona_experiment/v3/survey_v3.json), [`data/services/lib/taxonomy.py`](../../data/services/lib/taxonomy.py), [PR 29](https://github.com/mantiswriter/eligibility-navigator/pull/29), [PR 33](https://github.com/mantiswriter/eligibility-navigator/pull/33).
