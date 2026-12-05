# AMB-18: Mandarin, work visa, anxiety, first baby

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Seattle (Wallingford)
- Tests: Mandarin, visa holder, anxiety, first pregnancy
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

11 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Mandarin** | Chinese | "She says she prefers Mandarin." |  |
| help_wanted | **pregnancy_and_parenting_support, emotional_support** |  | "And someone to talk to." |  |
| pregnancy_status | **pregnant** |  | "She is 16 weeks." |  |
| due_date | **2027-05-21** |  | "She is 16 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | not stated | "they have no family here" |  |
| children_ages | **none** | not stated | "Is this your first baby?" |  |
| income_earned_monthly | not stated |  |  | 'Money is fine' has no amount. |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | **not_hard** | not stated | "Money is fine." |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **private** |  | "Is your insurance through his work?" |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated |  |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **yes** |  | "Is this your first baby?" |  |
| risk_factors | **perinatal_mental_health** |  | "She has panic at night." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **other_lawfully_present** |  | "his work visa" |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: The interpreter is joining. Ni hao.
I: She says she prefers Mandarin. She is 16 weeks.
C: How are you feeling?
I: She says very anxious. She has panic at night. Her husband works long hours at a tech company, and they have no family here.
C: Did you have anxiety before?
I: Yes, in China she saw a doctor. Here she does not know where to go.
C: Is your insurance through his work?
I: Yes. They are on visas, his work visa. Money is fine.
C: Is this your first baby?
I: Yes. She wants to learn how to care for a baby, a class in Chinese if possible. And someone to talk to.
```
