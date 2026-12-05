# AMB-23: Afghan family with asylum, Dari, food short

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Renton
- Tests: Dari, asylee, food runs out, missed visits
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

14 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Dari** | Other | "The Dari interpreter is here." |  |
| help_wanted | **food, transportation** | may also include: pregnancy_and_parenting_support, social_connection | "Food. Rides to the doctor." |  |
| pregnancy_status | **pregnant** |  | "She is 20 weeks pregnant." |  |
| due_date | **2027-04-23** |  | "She is 20 weeks pregnant." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "She, her husband, and four children" |  |
| children_ages | **3, 6, 9, 10** |  | "3, 6, 9 and 10" |  |
| income_earned_monthly | **2600** |  | "about 2,600" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated | often |  |  |
| hvs_food_ran_out | **often** |  | "Food is often not enough." |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | **yes** | not stated | "Sometimes she misses because the kids are sick." | Missed visits are blamed on sick kids, not rides. |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** |  | "Yes, all of them." |  |
| insurance | **medicaid** |  | "Yes, all of them." |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated |  |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "four children" |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **refugee_asylee** |  | "they have asylum now" |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **public_transit** |  | "The bus, with two transfers." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Salaam. The Dari interpreter is here.
I: She says thank you. She is 20 weeks pregnant.
C: You arrived last year?
I: Yes, from Afghanistan, they have asylum now. She, her husband, and four children, 3, 6, 9 and 10.
C: How are you managing?
I: Her husband works at the airport, cleaning, about 2,600. Rent is 2,100. Food is often not enough.
C: Do you have Apple Health?
I: Yes, all of them. And Basic Food, but it was cut when he started work.
C: How do you get to appointments?
I: The bus, with two transfers. Sometimes she misses because the kids are sick.
C: What help would be good?
I: Food. Rides to the doctor. She asks if there is a Muslim or Afghan women's group, and halal food.
```
