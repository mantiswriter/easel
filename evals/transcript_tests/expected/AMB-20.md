# AMB-20: Military spouse alone, Tricare, low mood

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Bremerton
- Tests: English, military family, postpartum, mood
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

11 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **childcare, emotional_support** | may also include: social_connection | "Child care for a couple of mornings so I can sleep." |  |
| pregnancy_status | **postpartum** |  | "She's two months." |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-10-04** |  | "She's two months." |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** | 2 | "I'm alone with her and my son" | Husband is deployed. |
| children_ages | **0, 2** |  | "he's 2" |  |
| income_earned_monthly | **4600** |  | "his pay is about 4,600" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | **not_hard** | not stated | "Money's fine" |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **other** |  | "Tricare." |  |
| infant_insurance | not stated | private |  | Baby's coverage isn't discussed; Tricare would be 'private' (Other) on this field. |
| employment | not stated |  |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "my son, he's 2" |  |
| risk_factors | **perinatal_mental_health** |  | "Some days I don't get out of bed." |  |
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
C: How's everything at home with the new baby?
P: Hard. My husband deployed three weeks after she was born. She's two months. I'm alone with her and my son, he's 2.
C: That's a lot. How's your mood?
P: I'm okay most days. Some days I don't get out of bed. My mom's in Texas.
C: Your score today is 12. Have you connected with anyone on base?
P: Not really. I don't know anyone yet. We just moved from San Diego.
C: Insurance?
P: Tricare. Money's fine, his pay is about 4,600.
C: What would help most?
P: Child care for a couple of mornings so I can sleep. And maybe other moms to talk to.
```
