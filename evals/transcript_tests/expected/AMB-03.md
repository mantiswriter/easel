# AMB-03: New pregnancy, alone, missed visit for no ride

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Spokane (Northeast)
- Tests: English, first pregnancy, due date from LMP, uninsured
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

13 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **health_coverage, transportation** |  | "Insurance, for sure. And getting to appointments." |  |
| pregnancy_status | **pregnant** |  | "So the test was positive." |  |
| due_date | **2027-07-03** |  | "September 26th, I think." | LMP + 280 days. |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** |  | "Just me." |  |
| children_ages | **none** | not stated | "Just me." |  |
| income_earned_monthly | **1600** |  | "I make maybe 1,600 a month." |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | **yes** |  | "I missed my last appointment because the bus didn't come." |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **none** |  | "No. I work at a grocery store" |  |
| infant_insurance | not stated |  |  |  |
| employment | **part_time** |  | "like 25 hours a week" |  |
| hours_worked_last_12mo | not stated | 1300 |  | Weekly hours given, but not how long she's worked there. |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **yes** |  | "First pregnancy?" |  |
| risk_factors | not stated |  |  |  |
| age | **24** |  | "I'm 24" |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **public_transit** | rideshare | "the bus didn't come" |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: So the test was positive. How are you feeling about that?
P: Honestly kind of freaked out. I'm 24, it wasn't planned. But I think I want to keep it.
C: Okay. Your last period was around the end of September?
P: September 26th, I think.
C: That puts you at about ten weeks. Do you have insurance?
P: No. I work at a grocery store, like 25 hours a week, I'm not on their plan. I make maybe 1,600 a month.
C: Anyone else at home?
P: Just me. My boyfriend isn't really in the picture.
C: First pregnancy?
P: Yeah.
C: How did you get here today?
P: My friend drove me. I don't have a car. I missed my last appointment because the bus didn't come.
C: We can help with that. What would help most right now?
P: Insurance, for sure. And getting to appointments. I can't keep asking my friend.
```
