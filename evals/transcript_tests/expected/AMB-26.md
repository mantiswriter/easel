# AMB-26: Marshallese, insulin cost, pharmacy denied

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Auburn
- Tests: Marshallese, diabetes, insurance unclear, 3 adults
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

12 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Marshallese** |  | "The Marshallese interpreter is on the phone." |  |
| help_wanted | **health_coverage, food, transportation** |  | "Help with insurance so she can get the insulin. Food. Rides." |  |
| pregnancy_status | **pregnant** |  | "She is 34 weeks." |  |
| due_date | **2027-01-15** |  | "She is 34 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **3** |  | "Her husband, his brother" |  |
| children_ages | **1, 4, 7, 9** |  | "1, 4, 7 and 9" |  |
| income_earned_monthly | **4000** |  | "about 4,000 together" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated | sometimes |  |  |
| hvs_food_ran_out | **sometimes** |  | "Sometimes the food runs out." |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated | yes |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **not_sure** | medicaid | "She was told she has Apple Health but the pharmacy said no." |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated |  |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "their four kids" |  |
| risk_factors | **diabetes** | may also include: high_risk_pregnancy, gestational_diabetes | "Your sugars are high. Are you taking the insulin?" |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **public_transit** |  | "The bus." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Iakwe. The Marshallese interpreter is on the phone.
I: She says iakwe. She is 34 weeks.
C: Your sugars are high. Are you taking the insulin?
I: She says sometimes. The insulin pen costs a lot. She was told she has Apple Health but the pharmacy said no.
C: We'll look into that today. Who's at home?
I: Her husband, his brother, and their four kids, 1, 4, 7 and 9. The men work at a warehouse, about 4,000 together.
C: Food?
I: Sometimes the food runs out.
C: Getting here?
I: The bus. Sometimes she has no money for the bus.
C: What would help?
I: Help with insurance so she can get the insulin. Food. Rides.
```
