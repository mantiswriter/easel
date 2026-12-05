# Intake fields

Any field may be omitted. Almost every field also accepts `declined`: treat `declined`, `not_sure` and a missing
field as **missing info**, never as "no". Source of the v3 fields: `evals/persona_experiment/v3/survey_v3.json`.

## Core fields (drive eligibility)

| Field | Type | Notes |
|-------|------|-------|
| `pregnancy_status` | enum: pregnant, postpartum, pregnancy_ended_no_birth, not_pregnant | |
| `due_date` / `birth_date` | date | One depending on status |
| `pregnancy_end_date` | date \| declined | When `pregnancy_status` = pregnancy_ended_no_birth |
| `expected_babies` | enum: one, twins_or_more, not_sure | Pregnant; ask only if it could change a result |
| `adults_in_household` | int \| declined | |
| `children_ages` | list of int \| none \| not_sure \| declined | Ages in years of children in the household |
| `household_size` | int | Include the unborn child(ren). If omitted, derive: adults + children + babies expected (1, or 2 for twins_or_more) |
| `state`, `county`, `zip` | string | |
| `income_earned_monthly` | number \| not_sure \| declined | Gross wages, USD/month |
| `income_other_monthly` | number \| none \| not_sure \| declined | Other income, USD/month |
| `household_income_monthly` | number | Gross, USD. If omitted, derive: earned + other |
| `age` | int | |
| `minor_lives_with_parents` | enum: yes, no, declined | Age under 18 |
| `insurance` | enum: none, medicaid, private, other | |
| `infant_insurance` | enum: apple_health, other, none, not_sure, declined | Postpartum; ask only if it could change a result |
| `immigration_status` | enum incl. `prefer_not_to_say` | Never required; treat as missing info |
| `current_benefits` | list: apple_health, basic_food, wic, tanf, ssi, public_housing, none, declined | Older values snap, medicaid map to basic_food, apple_health |
| `employment` | enum: full_time, part_time, multiple_jobs, self_employed, in_school, not_working, declined | Plus employer size / hours if known |
| `hours_worked_last_12mo` | int \| not_sure \| declined | Paid leave; ask only if it could change a result |
| `pfml_self_employed_opt_in` | enum: yes, no, not_sure | When employment = self_employed |
| `housing_status` | enum: stable, at_risk, doubled_up, shelter, hotel_motel, no_steady_place, declined | Categories follow McKinney-Vento (Early Head Start priority, free child care) |
| `child_special_health_needs` | enum: yes, no, not_sure, declined | Has children or a baby (CYSHCN referral) |
| `breastfeeding` | enum: yes, no, not_sure, declined | Postpartum; ask only if it could change a result |
| `first_pregnancy` | bool | Some home visiting programs |

## Ranking fields (order results only, never eligibility)

| Field | Type | Notes |
|-------|------|-------|
| `help_wanted` | list: food, housing, health_insurance, bills, child_care, rides, baby_supplies, utilities, phone_internet, emotional_support, time_off_work, pregnancy_baby_support, child_health_needs, declined | Asked first, always |
| `hvs_worried_food`, `hvs_food_ran_out` | enum: often, sometimes, never, declined | Hunger Vital Sign (Hager et al., Pediatrics 2010); positive if either is often or sometimes. Cite when used |
| `transport_barrier` | enum: yes, no, declined | Asked if rides not already picked |
| `risk_factors` | list: high_blood_pressure, diabetes, high_risk_pregnancy, depression_anxiety, substance_use, declined | Treatment programs are suggested only when substance_use is present |

Optional fit preferences (for ranking, not eligibility): `language`, `transport`, `religion`, `lgbtq_affirming`, `diet`, `safety`, `community`.

`community` (optional list, ranking only). Question: "Would you like services for a specific community?" The
communities the person chooses to name, from
`aian, black, african_immigrant, ethiopian, eritrean, somali, latino, asian, chinese, filipino, korean, vietnamese,
south_asian, pacific_islander, marshallese, mena, afghan, immigrant_refugee, deaf` (or `declined`). Labels and parent
groups are in `data/services/lib/taxonomy.py` (`COMMUNITIES`). It is never required, never shown to the engine and never
changes eligibility. A site run for the named community ranks higher; a site run for a different community ranks
lower only when the person named one. Skipping it changes nothing. An immigration answer other than citizen also
counts as `immigrant_refugee` for ranking.
