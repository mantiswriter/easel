# AMB-06: Vietnamese, salon owner, gestational diabetes

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Kent
- Tests: Vietnamese, self-employed, not opted in to Paid Leave, age 40
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

13 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Vietnamese** |  | "She prefers Vietnamese." |  |
| help_wanted | **time_off_work, money** |  | "Time off after the baby, and money if she cannot work." |  |
| pregnancy_status | **pregnant** |  | "You're 27 weeks." |  |
| due_date | **2027-03-05** |  | "You're 27 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | not stated | "She owns it with her husband." |  |
| children_ages | **6, 12, 15** |  | "She has three kids, 6, 12 and 15." |  |
| income_earned_monthly | **5000** |  | "about 5,000 a month for the family after the costs" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **private** |  | "They bought a plan from the exchange." |  |
| infant_insurance | not stated |  |  |  |
| employment | **self_employed** |  | "she is self-employed" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | **no** |  | "She never signed up for anything like that" |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "She has three kids" |  |
| risk_factors | **gestational_diabetes** | may also include: high_risk_pregnancy, diabetes | "We'll start insulin at night." |  |
| age | **40** |  | "Because you're 40" |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Chào chị. The interpreter is here. How's the sugar log?
I: She says the numbers after dinner are high, 160, 170. She is trying the diet.
C: We'll start insulin at night. Because you're 40 and with the diabetes, we'll do more ultrasounds. You're 27 weeks.
I: She says okay. She worries about the nail salon. She owns it with her husband. If she has many appointments, who works?
C: Is the salon your only income?
I: Yes, about 5,000 a month for the family after the costs. She has three kids, 6, 12 and 15.
C: Do you have insurance?
I: They bought a plan from the exchange. It is expensive.
C: After the baby, will you be able to take time off?
I: She says she does not know. She never signed up for anything like that, she is self-employed.
C: What help would be good?
I: Time off after the baby, and money if she cannot work. She prefers Vietnamese.
```
