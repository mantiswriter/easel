# AMB-17: Tagalog, nurse aide back to work, pumping

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Federal Way
- Tests: Tagalog, postpartum, breastfeeding at work
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

10 of 31 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Tagalog** |  | "I'm more comfortable in Tagalog" |  |
| help_wanted | **childcare, pregnancy_and_parenting_support** |  | "Help with breastfeeding at work, a pump maybe." |  |
| pregnancy_status | **postpartum** |  | "Born October 1st." |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-10-01** |  | "Born October 1st." |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | 3; not stated | "My husband and I make about 6,000 together." | Unclear whether the mother-in-law lives with them. |
| children_ages | **0, 7, 10** |  | "My other kids are 7 and 10" |  |
| household_income_monthly | **6000** |  | "about 6,000 together" |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **private** |  | "We have insurance through my job." |  |
| employment | not stated | full_time; part_time |  | Twelve-hour shifts, but weekly hours aren't given. |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | **yes** |  | "Yes, I want to keep going" |  |
| first_pregnancy | **no** |  | "My other kids" |  |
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
C: Kumusta! How's the baby?
P: She's good, two months. Born October 1st. I'm going back to work at the nursing home next week.
C: Are you still breastfeeding?
P: Yes, I want to keep going but I don't know how with my shifts. Twelve hours.
C: Who will watch the baby?
P: My mother-in-law, but only three days. My other kids are 7 and 10, they're in school.
C: How's money?
P: My husband and I make about 6,000 together. We have insurance through my job.
C: Anything you need?
P: Help with breastfeeding at work, a pump maybe. And child care for the other days. I'm more comfortable in Tagalog if there's someone.
```
