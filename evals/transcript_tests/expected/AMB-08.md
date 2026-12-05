# AMB-08: Spanish, farmworker family, sixth baby

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Pasco
- Tests: Spanish, large family, food runs out, age 41
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

12 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Spanish** | not stated | "Señora, how is the breathing today?" |  |
| help_wanted | **food, childcare, transportation** |  | "Food, and child care for the 3-year-old so she can rest. And rides to the doctor." |  |
| pregnancy_status | **pregnant** |  | "You're 22 weeks" |  |
| due_date | **2027-04-09** |  | "You're 22 weeks" |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | not stated | "Her husband works at the potato plant" |  |
| children_ages | **3, 6, 9, 12, 16** |  | "The kids are 3, 6, 9, 12 and 16." |  |
| income_earned_monthly | **3100** |  | "3,100 a month" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated | often |  |  |
| hvs_food_ran_out | **often** |  | "She says it often runs out in the third week." |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated | yes |  | 'Sometimes she has no ride' but no missed visit is mentioned. |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **snap** |  | "They get Basic Food." |  |
| insurance | not stated |  |  |  |
| infant_insurance | not stated |  |  |  |
| employment | **not_working** |  | "She stays home with the little ones." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "this is her sixth baby" |  |
| risk_factors | not stated | hypertension; high_risk_pregnancy; hypertension, high_risk_pregnancy |  | BP 138/88 and 'watching closely' but no diagnosis named. Asthma has no code. |
| age | **41** |  | "you're 41" |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated | rideshare |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Señora, how is the breathing today?
I: She says the asthma is worse with the dust from the fields. She uses the inhaler two or three times a day.
C: And your blood pressure is 138 over 88. You're 22 weeks, and you're 41, so we're watching closely.
I: She says yes, this is her sixth baby. The kids are 3, 6, 9, 12 and 16.
C: How is the family doing with food?
I: They get Basic Food. She says it often runs out in the third week.
C: Work?
I: Her husband works at the potato plant, 3,100 a month. She stays home with the little ones.
C: How did you get here today?
I: Her oldest drove her, but he has school. Sometimes she has no ride.
C: What would help?
I: Food, and child care for the 3-year-old so she can rest. And rides to the doctor.
```
