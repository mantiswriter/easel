# NEW-19: Screener answered in full: nothing needed right now

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Republic (Ferry)
- Tests: English, no needs, every screening answer is no or none, looks online
- Reviewer note: Tests the 'no' and 'none' answers: no help wanted is a real answer, not 'not stated'.

17 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **none_right_now** |  | "No, nothing right now." |  |
| pregnancy_status | **pregnant** |  | "You're 9 weeks today." |  |
| due_date | **2027-07-10** |  | "You're 9 weeks today." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "Just my husband and me." |  |
| children_ages | **none** | not stated | "This is our first." |  |
| income_earned_monthly | not stated |  |  |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | **not_hard** |  | "Not hard at all." |  |
| housing_status | not stated | stable |  |  |
| rent_late_12mo | **no** |  | "In the last year, was there a time you couldn't pay rent" |  |
| home_problems | **none** |  | "No, none of that." |  |
| transport_barrier | **no** |  | "No. We have two cars." |  |
| transport_barrier_daily | **no** |  | "No. We have two cars." |  |
| current_benefits | not stated |  |  |  |
| insurance | **private** |  | "Yes, through the district." |  |
| infant_insurance | not stated |  |  |  |
| employment | **full_time** |  | "I teach third grade here in Republic, full time." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **yes** |  | "This is our first." |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | **Ferry** |  | "here in Republic" |  |
| transport | **car** |  | "We have two cars." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | **self_serve_online** |  | "I'd just look online, probably." |  |

## Transcript

```
C: Congratulations. You're 9 weeks today. Our clinic asks everyone a few quick questions about needs, is that okay?
P: Sure.
C: Is there anything you'd like help with right now? Food, housing, bills, anything like that?
P: No, nothing right now. We're doing okay.
C: How hard is it to pay for basics like food, housing, medical care and heat?
P: Not hard at all.
C: In the last year, was there a time you couldn't pay rent or your mortgage on time?
P: No.
C: Any problems at home, like mold, pests, leaks, no heat, or a smoke alarm that doesn't work?
P: No, none of that. My husband would fix it anyway.
C: In the last year, have you missed a doctor visit, or work, because you didn't have a ride?
P: No. We have two cars.
C: Who's at home?
P: Just my husband and me. This is our first.
C: And work?
P: I teach third grade here in Republic, full time. He's with the Forest Service.
C: Insurance through the school?
P: Yes, through the district. We're both on it.
C: Great. If anything comes up, how would you like to get help?
P: I'd just look online, probably.
```
