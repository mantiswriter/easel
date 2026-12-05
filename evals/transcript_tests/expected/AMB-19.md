# AMB-19: DACA, dairy worker, no insurance

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Moses Lake
- Tests: English, DACA, uninsured, first pregnancy
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

12 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **health_coverage, food** |  | "Insurance first. And food if there's something." |  |
| pregnancy_status | **pregnant** |  | "You're about 9 weeks." |  |
| due_date | **2027-07-09** |  | "You're about 9 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "My boyfriend lives with me" |  |
| children_ages | **none** | not stated | "No, first one." |  |
| income_earned_monthly | **5300** |  | "About 2,800." | 2,800 + 2,500. |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | **sometimes** |  | "Sometimes we worry about it." |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated | stable |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **none** |  | "I don't have insurance." |  |
| infant_insurance | not stated |  |  |  |
| employment | **full_time** |  | "full-time, 40 hours" |  |
| hours_worked_last_12mo | not stated | 2080 |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **yes** |  | "No, first one." |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **daca** |  | "I have DACA." |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hi Daniela. You're about 9 weeks. Congratulations.
P: Thanks. I'm a little worried about the cost. I don't have insurance.
C: Are you working?
P: At a dairy, full-time, 40 hours. About 2,800. My boyfriend lives with me, he's 2,500.
C: Is it okay if I ask about status? It only matters for some programs.
P: I have DACA.
C: Thank you. Any other kids?
P: No, first one.
C: Food okay?
P: Sometimes we worry about it. Rent is a lot.
C: What can we help with?
P: Insurance first. And food if there's something.
```
