# AMB-25: Living in car, fentanyl, insurance lapsed

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Seattle (Georgetown / SODO)
- Tests: English, no steady place, substance use, first pregnancy
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

10 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **housing, food** | may also include: health_coverage | "A place to stay. Food." |  |
| pregnancy_status | **pregnant** |  | "You're about 26 weeks by the ultrasound." |  |
| due_date | **2027-03-12** |  | "You're about 26 weeks by the ultrasound." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | not stated |  |  |  |
| children_ages | **none** | not stated | "No. This is my first." |  |
| income_earned_monthly | not stated |  |  |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated | often |  |  |
| hvs_food_ran_out | **often** |  | "I run out all the time." |  |
| financial_strain | not stated |  |  |  |
| housing_status | **no_steady_place** | doubled_up | "My car, mostly, by the stadiums." |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **not_sure** |  | "I think it lapsed. I'm not sure." |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated |  |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **yes** |  | "This is my first." |  |
| risk_factors | **substance_use** |  | "Fentanyl, smoking." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated | car |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: I'm glad you came in. You're about 26 weeks by the ultrasound.
P: Okay. I didn't know.
C: Where are you staying?
P: My car, mostly, by the stadiums. Sometimes a friend's couch.
C: Are you using anything right now?
P: Fentanyl, smoking. I'm trying to cut down. I want to stop for the baby.
C: We can help with that, there's medication that's safe in pregnancy. Do you have Apple Health?
P: I think it lapsed. I'm not sure.
C: Any kids?
P: No. This is my first.
C: Are you eating?
P: Not much. Food banks sometimes. I run out all the time.
C: What do you want help with first?
P: A place to stay. Food. And whatever that medicine is.
```
