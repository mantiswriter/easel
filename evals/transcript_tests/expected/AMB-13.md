# AMB-13: Accountant on state paid leave, no infant care

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Vancouver
- Tests: English, postpartum, high income, child care waitlist
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

8 of 31 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **childcare** |  | "Just the child care." |  |
| pregnancy_status | **postpartum** |  | "Six weeks postpartum" |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-10-23** |  | "Six weeks postpartum" |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "Just the three of us." |  |
| children_ages | **0** |  | "My husband and the baby." |  |
| household_income_monthly | **9800** |  | "We make about 9,800 together." |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated | not_hard |  |  |
| housing_status | not stated | stable |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | not stated |  |  |  |
| employment | **full_time** |  | "I'm a full-time accountant" |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | not stated | yes |  |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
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
C: Six weeks postpartum, how are you healing?
P: Good. Back to almost normal. Just tired.
C: You mentioned work stress last time.
P: Yeah. I'm a full-time accountant, I've been there four years. I'm on paid leave now through the state, it ends in January.
C: Good. Who's at home?
P: My husband and the baby. Just the three of us. We make about 9,800 together.
C: And after leave?
P: That's my question. We can't find infant care anywhere. Every center has a waitlist until next fall.
C: Anything else?
P: No, we're okay otherwise. Just the child care.
```
