# AMB-24: Ranch family past Addy, no insurance, no internet

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Colville (rural Stevens County)
- Tests: English, rural, self-employed, county from town name
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

11 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **health_coverage, phone_internet, transportation** |  | "Insurance. Internet, honestly" |  |
| pregnancy_status | **pregnant** |  | "You're 15 weeks." |  |
| due_date | **2027-05-28** |  | "You're 15 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | not stated | 2 |  | 'We run cattle' doesn't say who. |
| children_ages | **2, 5, 8** |  | "2, 5 and 8" |  |
| income_earned_monthly | **3500** | not_sure | "maybe 3,500 a month in a good month" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **none** |  | "No. We let it go" |  |
| infant_insurance | not stated |  |  |  |
| employment | **self_employed** |  | "we run cattle" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "I've got three already" |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | **Stevens** | not stated | "We're out past Addy." | Addy is in Stevens County. |
| transport | **car** |  | "You drove an hour to get here?" |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: You drove an hour to get here?
P: Hour and ten. We're out past Addy. No cell service at the house.
C: You're 15 weeks. How are you feeling?
P: Okay. Tired. I've got three already, 2, 5 and 8, and we run cattle, so there's no break.
C: Do you have insurance?
P: No. We let it go, it was 1,400 a month for the family. The ranch makes maybe 3,500 a month in a good month, some months nothing.
C: You may qualify for Apple Health with a pregnancy. Have you applied?
P: I tried online but the internet at the library keeps cutting out.
C: Any other help you want?
P: Insurance. Internet, honestly, if there's anything. And gas money for these drives.
```
