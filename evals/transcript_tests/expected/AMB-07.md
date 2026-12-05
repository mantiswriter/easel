# AMB-07: Ukrainian parole, newborn, phone cut off

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Everett
- Tests: Ukrainian, humanitarian parole, postpartum, baby insurance unsure
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

12 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Ukrainian** | Russian | "Is Ukrainian okay with the interpreter?" |  |
| help_wanted | **baby_supplies, phone_internet** | may also include: health_coverage, pregnancy_and_parenting_support | "She asks for diapers and help with the phone." |  |
| pregnancy_status | **postpartum** |  | "Your baby is three weeks old." |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-11-13** |  | "Your baby is three weeks old." |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "She lives with her husband and their daughter" |  |
| children_ages | **0, 6** |  | "she is 6" |  |
| income_earned_monthly | **2900** |  | "He works at a warehouse, 2,900 a month." |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated | medicaid |  |  |
| insurance | **medicaid** | not stated; not_sure | "She had Apple Health for the pregnancy." |  |
| infant_insurance | **not_sure** |  | "She does not know if the baby is enrolled." |  |
| employment | not stated | not_working |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | **yes** |  | "She is breastfeeding" |  |
| first_pregnancy | **no** |  | "their daughter, she is 6" |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **other_lawfully_present** |  | "They came in 2023 with U4U, parole." |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Dobryi den. Is Ukrainian okay with the interpreter?
I: Yes, she says Ukrainian or Russian is fine.
C: Your baby is three weeks old. How is feeding?
I: She is breastfeeding, it hurts sometimes. She asks if there is a lactation person.
C: We have one. Who is at home with you?
I: She lives with her husband and their daughter, she is 6. They came in 2023 with U4U, parole.
C: Is your husband working?
I: He works at a warehouse, 2,900 a month.
C: Do you and the baby have insurance?
I: She had Apple Health for the pregnancy. She does not know if the baby is enrolled. And their phone plan was cut, she uses Wi-Fi only.
C: Okay. We should check the baby's coverage today. What else?
I: Diapers are very expensive. She asks for diapers and help with the phone.
```
