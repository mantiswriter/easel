# AMB-02: Spanish, postpartum, undocumented, diabetes

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Yakima
- Tests: Spanish, postpartum, undocumented, insurance unsure
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

16 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Spanish** | not stated | "Buenas tardes. I'll use the interpreter phone" | Inferred from the Spanish greeting and interpreter. |
| help_wanted | **health_coverage, childcare** |  | "She wants to know if she still has insurance." |  |
| pregnancy_status | **postpartum** |  | "born October 9" |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-10-09** |  | "born October 9" |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "Her husband and three other kids" |  |
| children_ages | **0, 4, 9, 13** |  | "4, 9 and 13" |  |
| income_earned_monthly | **2200** |  | "now maybe 2,200 a month" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | **sometimes** |  | "Sometimes it is tight, sometimes they worry." |  |
| hvs_food_ran_out | not stated | sometimes |  |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **wic, medicaid** |  | "The kids have WIC and Apple Health." |  |
| insurance | **not_sure** |  | "her Apple Health for pregnancy ended, she thinks" |  |
| infant_insurance | **medicaid** | not stated | "The kids have WIC and Apple Health." |  |
| employment | **not_working** |  | "she wants to go back to work packing in the spring" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | **yes** |  | "She is breastfeeding." |  |
| first_pregnancy | **no** |  | "three other kids" |  |
| risk_factors | **diabetes** |  | "She has diabetes from before, type 2." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **undocumented** |  | "she does not have papers" |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated | car |  | One car, the husband takes it; how she gets around isn't said. |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Buenas tardes. I'll use the interpreter phone, okay? How is the baby?
I: She says the baby is good, eight weeks old, born October 9. She is breastfeeding.
C: Great. Your sugar was high in pregnancy. Have you been checking?
I: She has diabetes from before, type 2. She says she stopped the metformin because her Apple Health for pregnancy ended, she thinks, and she cannot pay.
C: Let's check on that. Who is at home?
I: Her husband and three other kids, 4, 9 and 13. Her husband works in the orchards. In winter there is less work, now maybe 2,200 a month.
C: Does the family get Basic Food or WIC?
I: The kids have WIC and Apple Health. She doesn't want to apply for things for herself because she does not have papers.
C: Thank you for telling me. That stays here. Is food enough?
I: Sometimes it is tight, sometimes they worry.
C: Is there anything you want help with?
I: She wants to know if she still has insurance. And she needs child care for the 4-year-old because she wants to go back to work packing in the spring. They have one car, the husband takes it.
```
