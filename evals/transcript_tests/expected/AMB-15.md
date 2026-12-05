# AMB-15: Twins, student, skipping meals

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Olympia
- Tests: English, twins, student, food insecure
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

13 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **baby_supplies, food** | may also include: health_coverage | "Diapers, food, everything." |  |
| pregnancy_status | **pregnant** |  | "You're 12 weeks." |  |
| due_date | **2027-06-18** |  | "You're 12 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | **2** |  | "Twins!" |  |
| adults_in_household | **2** |  | "I live with my partner" |  |
| children_ages | not stated |  |  |  |
| income_earned_monthly | **1900** |  | "like 1,900 a month" |  |
| income_other_monthly | not stated | 0 |  | Financial aid goes to tuition. |
| hvs_worried_food | **sometimes** |  | "Sometimes we worry about it." |  |
| hvs_food_ran_out | **sometimes** | not stated | "We skip meals sometimes at the end of the month." |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **none** |  | "Are you on any benefits?" |  |
| insurance | **other** | private | "I have the student health plan." |  |
| infant_insurance | not stated |  |  |  |
| employment | **student** |  | "I'm a full-time student at Evergreen." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | not stated |  |  |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | **Thurston** | not stated | "I'm a full-time student at Evergreen." | Evergreen State College is in Olympia. |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: So, two heartbeats. Twins!
P: Oh my god. Okay. Okay.
C: You're 12 weeks. How are you doing otherwise?
P: I'm a full-time student at Evergreen. I live with my partner, he works at a coffee shop, like 1,900 a month. I get a little from financial aid but that goes to tuition.
C: Are you on any benefits?
P: No. I have the student health plan.
C: Food okay?
P: We skip meals sometimes at the end of the month. Sometimes we worry about it.
C: With twins you'll want to plan ahead.
P: I'm going to need two of everything. Diapers, food, everything. And will my insurance even cover twins?
```
