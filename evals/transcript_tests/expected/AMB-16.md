# AMB-16: Yakama, diabetes, broken car, mom on SSI

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Toppenish (Yakama Nation area)
- Tests: English, Native / tribal, diabetes, multigenerational
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

13 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **transportation, food, pregnancy_and_parenting_support** |  | "Rides, for sure. Food." |  |
| pregnancy_status | **pregnant** |  | "You're 25 weeks." |  |
| due_date | **2027-03-19** |  | "You're 25 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "Me, my mom, and my three" |  |
| children_ages | **4, 8, 11** |  | "4, 8 and 11" |  |
| income_earned_monthly | **2300** |  | "like 2,300 a month" |  |
| income_other_monthly | not stated | not_sure |  | Mom's SSI amount isn't said. |
| hvs_worried_food | not stated | sometimes |  |  |
| hvs_food_ran_out | **sometimes** |  | "Sometimes it runs out before the end of the month." |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated | yes |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **ssi** |  | "My mom gets SSI." |  |
| insurance | not stated |  |  |  |
| infant_insurance | not stated |  |  |  |
| employment | **part_time** |  | "I work at the casino, 30 hours" |  |
| hours_worked_last_12mo | not stated | 1560 |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "my three" |  |
| risk_factors | **diabetes** | may also include: high_risk_pregnancy | "I've had diabetes since my last pregnancy" |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **rideshare** | car | "My cousin drives me when she can." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Good to see you again. You're 25 weeks. How's the sugar?
P: Not great. I've had diabetes since my last pregnancy, it never went away.
C: We'll adjust the insulin. Do you see anyone at the IHS clinic too?
P: Sometimes, for the kids. I'm enrolled Yakama.
C: How are things at home?
P: Me, my mom, and my three, 4, 8 and 11. My mom gets SSI. I work at the casino, 30 hours, like 2,300 a month.
C: Getting here okay?
P: It's 20 miles. My car's been broken two months. My cousin drives me when she can.
C: Food?
P: Sometimes it runs out before the end of the month.
C: What would help?
P: Rides, for sure. Food. And I'd like a Native doula or someone from the community.
```
