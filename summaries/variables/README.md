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
| Pregnancy ended without a birth | (no date asked) | Removed 2026-12-05 | The engine assumes it ended within the last year and flags it |
| Pregnant, only if it changes a result | `expected_babies` | One baby, or twins or more | `one`, `twins_or_more`, `not_sure` |
| Only if it changes a result | `first_pregnancy` | "Is this your first baby?" | yes / no |

- **Gestational week is derived:** weeks pregnant = 40 minus the weeks left until the due date. It is used for deadlines such as Nurse-Family Partnership, which enrolls by week 28.
- **Postpartum timing is derived** from `birth_date` (days since birth), for programs that last through the baby's first year, such as Apple Health's 12 months of postpartum coverage.
- **No EHR fields yet.** Nothing in the repo reads gestational age, LMP or EDD from an EHR. If the EHR stores EDD or gestational age, either converts to `due_date` (EDD is the due date; gestational age plus today's date gives it). An EHR delivery date maps to `birth_date`.
- Unknown or declined answers are treated as missing information, never as "no".

## Merged form fields (Isaac's edits, 2026-12-05)

The team's 34 fields are the base. Isaac's edits to our extra fields:

| Our field | Decision |
| --- | --- |
| `pregnancy_end_date` | Removed |
| `infant_insurance` | Removed |
| `hours_worked_last_12mo` | Removed |
| `pfml_self_employed_opt_in` | Removed |
| `lgbtq_affirming` | Grouped under the team's "Identity-matched care preferences" |
| `transport_barrier`, `transport_barrier_daily` | Removed; use the team's "Transportation (car, transit, none)" |
| `financial_strain`, `rent_late_12mo`, `home_problems`, Hunger Vital Sign items | Listed as parts of the team's "Social needs" |
| `income_earned_monthly`, `income_other_monthly` | One field, the team's "Income" |
| `breastfeeding`, `child_special_health_needs`, `minor_lives_with_parents`, `expected_babies`, `safety` | Not yet decided; not on the team's form |
| `adults_in_household`, `children_ages` | Not yet decided; the team has household size and children under 5 |

**Status: done** (PR on 2026-12-05). The removed fields are gone from the intake contract, survey, engine, demo form and test data. The engine no longer asks for them:

- Paid Leave: anyone working now gets "check" (needs review) with a note to confirm 820 hours at paidleave.wa.gov, instead of a yes or no from hours worked. Not working or in school is "not eligible". Self-employed people get the note that they are covered only if they opted in.
- Pregnancy ended without a birth: Apple Health after-pregnancy coverage assumes the end was within the last year (flagged).
- Income: one `household_income_monthly`, all household money before tax. TANF and Pregnant Women Assistance, whose limits count only earnings, show "check" instead of "not eligible" when someone over the limit isn't working.
- Transportation: `transport` is car, transit or none. "None" also adds help with rides.

Effect on the 100 synthetic run 3 profiles: questions asked fall from 19.7 to 16.8 on average. Programs a client can act on fall from 6.6 to 6.2, mostly because Paid Leave is now "check" (56 profiles) rather than "yes now" or "yes later" (42 before). Without the baby's insurance, 5 babies already on Apple Health are no longer counted as enrolled. The 170 edge-case profiles all still pass.

## Crosswalk with the team's intake form

Of the 34 fields on Meagan and Jess's form, 16 match ours, 5 match at a different level of detail, 5 match in part and 8 are not in our intake. All 5 of their "priority ask at minimum" fields are covered at least in part. This comparison was made before Isaac's edits above, so it still names the removed fields.

**Their 5 priority fields:** job status and social needs match. Income matches at a finer level (we split wages from other income, monthly before tax). Priorities match at a different level (our `help_wanted` is a pick list, not free text). Current and prior resources match in part (we record current benefits, not prior resources).

**Not in our intake (8):** consent to record, contact phone and address (we deliberately store none so far), interpreter preference, tribal enrollment, gender identity, sexuality, race and ethnicity (by design; PR 29's opt-in community question is used for matching instead), and marital status. None of these changes eligibility under our current rules. Tribal enrollment could matter for tribal programs, which are rows only from the tribe's own page.

**Matched in part (5):** how and when to reach them (we have the channel, not safe times or message language), childcare needs, faith-based preference (our `religion` field has no defined values), chronic conditions, and current and prior resources.

**Ours that their form lacks, and that change eligibility:** `pregnancy_end_date` (coverage after a pregnancy ends), `expected_babies`, `minor_lives_with_parents`, `infant_insurance`, `hours_worked_last_12mo` and `pfml_self_employed_opt_in` (Paid Leave), `child_special_health_needs` (CYSHCN), `breastfeeding` (WIC length), and the split of `adults_in_household` and `children_ages`. Ranking-only fields they lack: the Hunger Vital Sign items, `risk_factors`, `safety`, and PR 33's `financial_strain`, `rent_late_12mo` and `home_problems`.

**Their source column:** 11 fields come from the EHR alone or EHR first (age, pregnancy status, gestational week, county or ZIP, contact info, spoken language, insurance, social needs screen, gender identity, race and ethnicity, chronic conditions). 5 come from the EHR or the conversation, and 18 from the conversation only (ambient). Our intake has no source column; any field can be filled from either.

| Team field | Their source | Priority | Our field | Match | Notes |
| --- | --- | --- | --- | --- | --- |
| Consent to record | Ambient, before the conversation | | — | Missing on ours | We have no consent field. The web demo extracts from a transcript but does not record consent. |
| Age | EHR | | `age` | Same | |
| Pregnant or postpartum | EHR | | `pregnancy_status` | Same | Ours also has pregnancy_ended_no_birth, which keeps a year of coverage. |
| Gestational week | EHR | | derived from `due_date` | Different granularity | We never ask it; weeks = 40 minus weeks left to the due date. Send either one. |
| Due date, or delivery date if postpartum | EHR or ambient | | `due_date`, `birth_date` | Same | Ours also has `pregnancy_end_date`. |
| First pregnancy | EHR or ambient | | `first_pregnancy` | Same | Asked only when it could change a result (home visiting). |
| County or ZIP code | EHR address, else ambient | | `county`, `zip` | Same | |
| Contact info: phone and address | EHR, updated by ambient | | — | Missing on ours | Deliberate so far: the project stores no phone numbers or addresses. |
| How and when to reach them (phone or text, message language, safe times) | Ambient | | `contact_preference` (PR 29), `followup_preference` (PR 33) | Partial | We have the channel. No safe times and no message language. |
| Spoken and written language | EHR | | `language` | Different granularity | Ours is one language for ranking; no spoken vs written split. |
| Language of care preference (interpreter acceptable or not) | Ambient, only if it comes up | | — | Missing on ours | |
| Insurance status | EHR | | `insurance`, `infant_insurance` | Same | Ours adds the baby's insurance. |
| Current enrollment: Apple Health, WIC, Basic Food, TANF | Ambient | | `current_benefits` | Same | Ours also lists SSI and public housing. |
| Current and prior resources | Ambient | Yes | `current_benefits` | Partial | Current benefits only; no prior resources or past referrals. |
| Income | Ambient | Yes | `income_earned_monthly`, `income_other_monthly` | Different granularity | Ours splits wages and other income, monthly before tax, because limits use gross monthly income. |
| Job status | Ambient | Yes | `employment`, `hours_worked_last_12mo` | Same | Hours worked drives Paid Leave. |
| Household size, counting the pregnancy | Ambient | | `household_size` (or `adults_in_household` + `children_ages` + `expected_babies`) | Same | Ours counts twins as two. |
| Children under 5 in the household | EHR or ambient | | `children_ages` | Different granularity | Ours has every child's age, which gives under-5 too. |
| Housing status | Ambient | | `housing_status`; PR 33 adds `rent_late_12mo`, `home_problems` | Same | |
| Transportation (car, transit, none) | Ambient | | `transport`, `transport_barrier`; PR 33 adds `transport_barrier_daily` | Same | |
| Childcare needs | Ambient | | `help_wanted` = child_care | Partial | A yes via the needs list; no detail (ages, hours). |
| Disability or accessibility needs | EHR or ambient | | `disability` (PR 29), `child_special_health_needs` | Same | Pending PR 29. |
| Social needs | EHR screen, updated by ambient | Yes | `hvs_*`, `transport_barrier`, `housing_status`; PR 33 adds `financial_strain`, `rent_late_12mo`, `home_problems` | Same | With PR 33 we cover every Kaiser screener domain. |
| Food insecurity and dietary restrictions | Ambient | | `hvs_worried_food`, `hvs_food_ran_out`, `diet` | Same | |
| Priorities, as the patient names them | Ambient | Yes | `help_wanted` | Different granularity | Ours is a pick list, not free text, and not ranked. |
| Faith-based services: wanted, acceptable or not wanted | Ambient | | `religion` (fit preference) | Partial | Field exists but its values are not defined; theirs has three levels. |
| Tribal enrollment | EHR or ambient | | — | Missing on ours | Tribal programs are rows only from the tribe's own page (2026-12-06). |
| Citizenship or immigration status | Ambient, optional | | `immigration_status` | Same | Both default to prefer not to say. |
| Gender identity | EHR, optional | | — | Missing on ours | We only ask for an LGBTQ+ affirming preference. |
| Sexuality | Ambient, optional | | — | Missing on ours | Same: `lgbtq_affirming` preference only. |
| Race and ethnicity | EHR | | — | Missing on ours | By design. PR 29's opt-in `community` question replaces it for matching; nothing is inferred. |
| Marital status | Ambient | | — | Missing on ours | No current rule uses it. |
| Chronic conditions | EHR | | `risk_factors`; `disability` = chronic_illness (PR 29) | Partial | Ours covers high blood pressure, diabetes, high-risk pregnancy, depression or anxiety, substance use. |
| Identity-matched care preferences | Ambient, if raised | | `community` (PR 29), `lgbtq_affirming` | Same | Pending PR 29. Ranking only, never inferred. |

## Intake form fields

Every field is optional, and almost all accept `declined`. Eligibility fields change which programs a client qualifies for. Ranking fields only change the order of services shown. This is the list after Isaac's edits (2026-12-05).

### Eligibility fields

| Field | Meaning | Type | Allowed values |
| --- | --- | --- | --- |
| `pregnancy_status` | Pregnant now or in the last year | one choice | pregnant, postpartum, pregnancy_ended_no_birth, not_pregnant, not_sure |
| `due_date` | Baby's due date (if pregnant) | date | YYYY-MM-DD; a month is fine |
| `birth_date` | Baby's birth date (if postpartum) | date | YYYY-MM-DD |
| `expected_babies` | One baby or more | one choice | one, twins_or_more, not_sure |
| `first_pregnancy` | First baby | yes/no | true, false |
| `age` | Client's age | number | years |
| `minor_lives_with_parents` | Under 18 and lives with a parent | one choice | yes, no |
| `adults_in_household` | Adults who share money or food, client included | number | count |
| `children_ages` | Ages of children in the home (not the baby on the way) | list of numbers | years, or none, not_sure |
| `household_size` | Everyone in the household, unborn baby included | number | derived if blank: adults + children + babies expected |
| `state`, `county`, `zip` | Where the client lives | text | WA county name; 5-digit ZIP |
| `household_income_monthly` | Income: all household money before tax (pay plus child support, unemployment, SSI, Social Security) | number | US dollars per month, or not_sure |
| `insurance` | Client's health insurance | one choice | none, medicaid (Apple Health), private, other |
| `immigration_status` | Optional; only matters for Basic Food and cash help | one choice | us_citizen, lpr_5yr_plus, lpr_under_5yr, refugee_asylee, other_lawfully_present, daca, undocumented, prefer_not_to_say |
| `current_benefits` | Benefits received now | list | apple_health, basic_food, wic, tanf, ssi, public_housing, none |
| `employment` | Work or school | one choice | full_time, part_time, multiple_jobs, self_employed, in_school, not_working |
| `housing_status` | Where the client is staying | one choice | stable, at_risk, doubled_up, shelter, hotel_motel, no_steady_place |
| `child_special_health_needs` | A child with extra health needs | one choice | yes, no, not_sure |
| `breastfeeding` | Breastfeeding (postpartum) | one choice | yes, no, not_sure |

### Ranking fields (order of results only)

| Field | Meaning | Type | Allowed values |
| --- | --- | --- | --- |
| `help_wanted` | What the client wants help with; asked first | list | food, housing, health_insurance, bills, child_care, rides, baby_supplies, utilities, phone_internet, emotional_support, time_off_work, pregnancy_baby_support, child_health_needs, disability_support, home_repair_safety, legal_help, employment, social_connection, caregiver_support, pet_care, none_right_now |
| `hvs_worried_food`, `hvs_food_ran_out` (Social needs) | Hunger Vital Sign food screen, last 12 months | one choice each | often, sometimes, never |
| `risk_factors` | Health flags | list | high_blood_pressure, diabetes, high_risk_pregnancy, depression_anxiety, substance_use |
| `transport` | Transportation | one choice | car, public_transit, none (none also adds help with rides) |
| `language`, `religion`, `diet`, `safety` | Fit preferences | varies | |
| `lgbtq_affirming` | Identity-matched care preferences: LGBTQ+ affirming place | one choice | required, preferred, no_preference |
| `community` (Identity-matched care preferences) | "Would you like services for a specific community?" Never inferred | list | black, african, ethiopian, eritrean, somali, latino, indigenous_latin_american, american_indian_alaska_native, asian, chinese, filipino, korean, vietnamese, south_asian, pacific_islander, marshallese, middle_eastern_north_african, afghan, immigrant_refugee, deaf |
| `disability` | "Do you have a disability, or are you neurodivergent?" | list | autistic, deaf, blind_low_vision, physical, intellectual_developmental, mental_health, brain_injury, chronic_illness, other, none |
| `contact_preference` | Easiest way to reach a service | list | call, text_or_online, in_person |
| `financial_strain` (Social needs) | How hard it is to pay for basics (AHC screener item) | one choice | very_hard, somewhat_hard, not_hard |
| `rent_late_12mo` (Social needs) | Could not pay rent or mortgage on time, last 12 months | one choice | yes, no, not_applicable |
| `home_problems` (Social needs) | Problems in the home (AHC screener item) | list | pests, mold, lead, no_heat, stove, smoke_alarm, water_leaks, none |
| `followup_preference` | How the client wants follow-up | one choice | navigator_call, text, client_calls, self_serve_online |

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

Team form: "Intake form fields - Form fields" (Meagan and Jess, shared 2026-12-05).

Sources: [`docs/intake-fields.md`](../../docs/intake-fields.md), [`survey_v3.json`](../../evals/persona_experiment/v3/survey_v3.json), [`data/services/lib/taxonomy.py`](../../data/services/lib/taxonomy.py), [PR 29](https://github.com/mantiswriter/eligibility-navigator/pull/29), [PR 33](https://github.com/mantiswriter/eligibility-navigator/pull/33).
