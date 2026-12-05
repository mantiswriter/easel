# Intake fields

Any field may be omitted. Almost every field also accepts `declined`: treat `declined`, `not_sure` and a missing
field as **missing info**, never as "no". Source of the v3 fields: `evals/persona_experiment/v3/survey_v3.json`.

## Core fields (drive eligibility)

| Field | Type | Notes |
|-------|------|-------|
| `pregnancy_status` | enum: pregnant, postpartum, pregnancy_ended_no_birth, not_pregnant | |
| `due_date` / `birth_date` | date | One depending on status |
| `expected_babies` | enum: one, twins_or_more, not_sure | Pregnant; ask only if it could change a result |
| `adults_in_household` | int \| declined | |
| `children_ages` | list of int \| none \| not_sure \| declined | Ages in years of children in the household |
| `household_size` | int | Include the unborn child(ren). If omitted, derive: adults + children + babies expected (1, or 2 for twins_or_more) |
| `state`, `county`, `zip` | string | |
| `household_income_monthly` | number \| not_sure \| declined | One income question: all household money before tax, USD/month (pay from work plus child support, unemployment, SSI/SSDI, Social Security, cash help; food benefits don't count). Older data with `income_earned_monthly` + `income_other_monthly` is summed by the engine's `normalize()` |
| `age` | int | |
| `minor_lives_with_parents` | enum: yes, no, declined | Age under 18 |
| `insurance` | enum: none, medicaid, private, other | |
| `immigration_status` | enum incl. `prefer_not_to_say` | Never required; treat as missing info |
| `current_benefits` | list: apple_health, basic_food, wic, tanf, ssi, public_housing, none, declined | Older values snap, medicaid map to basic_food, apple_health |
| `employment` | enum: full_time, part_time, multiple_jobs, self_employed, in_school, not_working, declined | Hours worked are not asked: Paid Leave is shown as "check" (needs_review) for anyone working |
| `housing_status` | enum: stable, at_risk, doubled_up, shelter, hotel_motel, no_steady_place, declined | Categories follow McKinney-Vento (Early Head Start priority, free child care) |
| `child_special_health_needs` | enum: yes, no, not_sure, declined | Has children or a baby (CYSHCN referral) |
| `breastfeeding` | enum: yes, no, not_sure, declined | Postpartum; ask only if it could change a result |
| `first_pregnancy` | bool | Some home visiting programs |

## Ranking fields (order results only, never eligibility)

| Field | Type | Notes |
|-------|------|-------|
| `help_wanted` | list: food, housing, health_insurance, bills, child_care, rides, baby_supplies, utilities, phone_internet, emotional_support, time_off_work, pregnancy_baby_support, child_health_needs, disability_support, social_connection, caregiver_support, pet_care, employment, education, financial_strain, legal_help, clothing_household, home_repair_safety, medications, dental, family_planning, quit_tobacco, immunizations, child_support, id_documents, car_seat, breast_pump, hygiene, diabetes, none_right_now, declined | Asked first, always. `rides` covers appointments, work and errands. `none_right_now` is a real answer (not missing info), different from `declined`, and is never combined with other codes. New codes map to service tags in `data/services/recommend.py` `NEED_TAGS` |
| **Social needs** (group) | | The screening items below are asked together as one "Social needs" section: food (Hunger Vital Sign), financial strain, rent late, home problems |
| `hvs_worried_food`, `hvs_food_ran_out` | enum: often, sometimes, never, declined | Hunger Vital Sign (Hager et al., Pediatrics 2010); positive if either is often or sometimes. Cite when used |
| `financial_strain` | enum: very_hard, somewhat_hard, not_hard, declined | AHC HRSN financial strain item ("How hard is it for you to pay for the very basics..."). Positive if very or somewhat hard: screened need `financial_strain`. Cite when used |
| `rent_late_12mo` | enum: yes, no, not_applicable, declined | Could not pay rent or mortgage on time, last 12 months. Asked if `housing_status` is stable or at_risk. Yes adds screened need `housing` |
| `home_problems` | list: pests, mold, lead, no_heat, stove, smoke_alarm, water_leaks, none, declined | AHC HRSN housing quality item, cite when used. Any problem adds screened need `home_repair_safety`. Service tags: lead -> `lead_hazard`; no_heat -> `energy_assistance`, `weatherization`; pests, mold, stove, water_leaks -> `home_repair`; smoke_alarm -> `smoke_alarm`. Not asked in a shelter or with no steady place |
| `followup_preference` | enum: navigator_call, text, client_calls, self_serve_online, declined | How the client wants help. Follow-up only, never eligibility or order. No phone number is stored in this project |
| `risk_factors` | list: high_blood_pressure, diabetes, high_risk_pregnancy, depression_anxiety, substance_use, declined | Treatment programs are suggested only when substance_use is present |

Optional fit preferences (for ranking, not eligibility): `language`, `transport`, `religion`, `diet`, `safety`, `disability`, `contact_preference`, and the **Identity-matched care preferences** group (`lgbtq_affirming`, `community`).

`transport` (one question, "Transportation"): car, public_transit, none. Sets how far a site can be (none 5 km, transit 15 km, car 40 km). `none` also screens in the `transportation` need (rides and fare help). Rides from friends or family count as none. The older ride-barrier questions (`transport_barrier`, `transport_barrier_daily`) were removed on 2026-12-05.

**Identity-matched care preferences** (group): `lgbtq_affirming` (required, preferred, no_preference) and `community` below, asked together. Each only raises sites whose own words say so.

`community` (optional list, blank or `declined` = no preference): black, african, ethiopian, eritrean, somali, latino, indigenous_latin_american, american_indian_alaska_native, asian, chinese, filipino, korean, vietnamese, south_asian, pacific_islander, marshallese, middle_eastern_north_african, afghan, immigrant_refugee, deaf. Asked as "Would you like services for a specific community?" A narrow choice also matches its parent group (korean matches asian sites) and sites for communities of color; a broad choice does not match a narrow site. Codes and the map from each service's own wording live in `data/services/lib/taxonomy.py`. It only raises services whose own page names that community (`culturally_specific_for`), and lets DSHS community-specific domestic violence programs be offered. It never affects eligibility, never lowers or removes a site, and is never inferred from language, name, immigration status or anything else. There is no race or ethnicity question.

`disability` (optional list, blank, `none` or `declined` = no answer): autistic, deaf, blind_low_vision, physical, intellectual_developmental, mental_health, brain_injury, chronic_illness, other. Asked as "Do you have a disability, or are you neurodivergent?" Any answer screens in the `disability_support` need (also screened when `child_special_health_needs` is yes), which disability services meet (independent living centers, Parent to Parent, Deaf and Blind services, DDA intake, disability advocacy). Sites carry the disabilities they serve in `attributes.disabilities_served`, in the DOH list's or the org's own words; `lib/taxonomy.py` maps each wording to codes. A site for one kind of disability is offered only to someone who named it (or, for a family-serving site, a parent whose child has special health needs; a depression or anxiety screen counts for mental health peer groups), and a matching site gets a ranking boost. Choosing the Deaf community counts as `deaf`. Never inferred from a diagnosis, medication, behavior or a child's needs, and never affects eligibility.

`contact_preference` (optional list): call, text_or_online, in_person. Raises sites reachable that way (site `modality`: phone, virtual, in_person). Ranking only.

The ranking fields above cover every domain of Kaiser Permanente's Brief Social Health Screener (food, housing, housing quality, transportation, finances, help wanted, assistance preference). Kaiser's wording is not copied; the two AHC items are used under CMS's published citation terms. See `evals/persona_experiment/v3/SOURCES_RUN3.md`.
