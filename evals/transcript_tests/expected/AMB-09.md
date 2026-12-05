# AMB-09: 19, lives with mom, first baby, mom present

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Bellingham
- Tests: English, young parent, support person speaks, student
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

11 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **pregnancy_and_parenting_support, health_coverage** |  | "I want to know if I can get my own insurance" |  |
| pregnancy_status | **pregnant** |  | "about 14 weeks along" |  |
| due_date | **2027-06-04** |  | "about 14 weeks along" |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "with my mom and my little brother" |  |
| children_ages | **12** |  | "he's 12" |  |
| income_earned_monthly | **4200** |  | "I make about 4,200 a month." |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated | stable |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **private** |  | "Kayla's on my insurance until she's 26." |  |
| infant_insurance | not stated |  |  |  |
| employment | **student** |  | "I'm doing community college part-time." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **yes** | not stated | "someone who helps first-time moms" | Implied by 'I don't know anything about babies' and first-time moms. |
| risk_factors | not stated |  |  |  |
| age | **19** |  | "You're 19" |  |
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
C: Hi Kayla. Is it okay if your mom stays for this part?
P: Yeah, it's fine.
C: You're 19, and about 14 weeks along. How are you feeling?
P: Sick in the mornings. Kind of scared. I don't know anything about babies.
C: That's normal. Are you living at home?
P: Yeah, with my mom and my little brother, he's 12. My mom works at the hospital.
S: I make about 4,200 a month. Kayla's on my insurance until she's 26.
C: Are you working or in school, Kayla?
P: I'm doing community college part-time. No job right now.
C: Would it help to have a nurse visit you at home, someone who helps first-time moms through the whole thing?
P: That would be really nice actually.
C: Anything else?
P: Maybe a class? And I want to know if I can get my own insurance, so my mom doesn't see everything.
```
