# Glossary

## Programs (engine keys in `engine_v3.py`)

| Key | Program |
|---|---|
| `apple_health_pregnancy` | Apple Health (WA Medicaid) for pregnancy and 12 months after pregnancy. HCA chart line 215% FPL (statute 210%) |
| `apple_health_kids` | Apple Health for Kids; baby/children, up to 317% FPL with a premium at the top |
| `wic` | WIC nutrition program (DOH). Adjunctive eligibility through Apple Health / Basic Food / TANF |
| `basic_food` | WA's SNAP. 200% FPL for categorically eligible households |
| `paid_family_leave` | WA Paid Family & Medical Leave (ESD); hours worked; self-employed must opt in |
| `first_steps` | First Steps: Maternity Support Services (MSS) and Infant Case Management (ICM), HCA, for Apple Health clients |
| `pregnant_women_assistance` | PWA cash program (DSHS) |
| `tanf` | TANF / WorkFirst cash (DSHS) |
| `lifeline` | Lifeline phone/internet discount (FCC) |
| `liheap` | LIHEAP energy bill help (Commerce, local agencies); funding-limited |
| `early_head_start` | Early Head Start (expectant families, 0–3); slot-limited; homeless families qualify without an income test |
| `nurse_family_partnership` | NFP nurse home visiting; first-time parents, ≤28 weeks |
| `perinatal_support_wa` | Perinatal Support Washington (warm line, groups) |
| `diaper_program` | WA Diaper Program distributors |
| `working_connections_child_care` | WCCC child care subsidy (DCYF), 60% state median income |
| `apple_health_rides` | NEMT: Apple Health nonemergency rides via regional brokers (HCA) |
| `housing_coordinated_entry` | County coordinated entry for homelessness (Commerce) |
| `family_planning_only` | Apple Health Family Planning Only (HCA): birth control and family planning visits at or below 260% FPL for people not pregnant and not on other Apple Health; any immigration status; insured people 26 or younger can use it confidentially |
| `cyshcn` | Children and Youth with Special Health Care Needs coordinators (DOH, local health) |

## Statuses
- **eligible_now / eligible_later**: qualifies today / from a date (e.g. after birth).
- **likely_fit**: nonprofit or funding/slot-limited program; "contact to confirm", never shown as hard eligible.
- **missing_info**: an answer is needed to decide (including `not_sure`).
- **declined**: the person chose "Prefer not to answer"; not asked again, not counted as a gap.
- **needs_review**: rules can't settle it (e.g. H.R.1 immigrant SNAP changes).
- **not_eligible**: clearly not; drives site exclusions in the recommender.

## Terms
- **FPL**: federal poverty level (HHS guidelines). **SMI**: state median income. **AMI**: area median income.
- **Categorical eligibility (CE)**: qualifying for one program through another.
- **Doubled-up**: staying with family or friends because you can't afford your own place; counts as homeless under
  McKinney-Vento for Head Start.
- **Hunger Vital Sign (HVS)**: 2-question validated food insecurity screen.
- **Ambient listening**: recording of the clinic visit used to draft the intake.
- **Navigator-picked (benchmark)**: a navigator skims Unite Us's top 8 and skips obvious misfits.
- **Core fit**: benchmark score, need + eligibility + access + language + contact, /10.
- **Direct vs indirect match**: a site that gives the help itself vs. a hotline/navigator that helps you apply.
- **Burden score / badges**: access signs confirmed by a source (walk-in, no ID, near transit...); unknown never
  counts as easy.
- **Exclusion**: a site hidden because every program it exists for is `not_eligible`, with rule ids.
- **CSO**: DSHS Community Services Office. **CAA**: community action agency. **EFAP**: state food assistance.
  **ECEAP**: WA preschool (3–5). **HRSA/FQHC**: federal health centers. **NPPES/NPI**: national provider registry
  (NPI-1 individual, NPI-2 organization). **DV/SA**: domestic violence / sexual assault.
- **Lanes A–D**: extraction, engine+API, web, data+evals (see `CLAUDE.md`).
