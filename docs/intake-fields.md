# Intake fields

Core fields (drive eligibility):

| Field | Type | Notes |
|-------|------|-------|
| `pregnancy_status` | enum: pregnant, postpartum, not_pregnant | |
| `due_date` / `birth_date` | date | One depending on status |
| `household_size` | int | Include the unborn child(ren) |
| `state`, `zip` | string | |
| `household_income_monthly` | number | Gross, USD |
| `age` | int | |
| `insurance` | enum: none, medicaid, private, other | |
| `immigration_status` | enum incl. `prefer_not_to_say` | Never required; treat as missing info |
| `current_benefits` | list | e.g. snap, wic, tanf, medicaid |
| `employment` | enum + employer size / hours if known | Paid leave eligibility |
| `first_pregnancy` | bool | Some home visiting programs |
| `risk_factors` | list | e.g. high_risk_pregnancy, substance_use, teen |

Optional fit preferences (for ranking, not eligibility): `language`, `transport`, `religion`, `lgbtq_affirming`, `diet`, `safety`.
