# AMB-11: Baby with Down syndrome, mom on leave

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Wenatchee
- Tests: Spanish, child with special health needs, on leave from job, diabetes
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

14 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Spanish** | not stated | "Hola." |  |
| help_wanted | **child_health, childcare** |  | "Someone who helps with Mateo's appointments and therapies." |  |
| pregnancy_status | **postpartum** |  | "he is six months, born in June" |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-06-15** |  | "born in June" | Any date in June is right. |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | not stated | "Her husband drives" |  |
| children_ages | **0, 5, 8, 14** |  | "They also have three girls, 5, 8 and 14." |  |
| income_earned_monthly | **3800** | 6200 | "Her husband makes 3,800" | She earns nothing while on leave. |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** |  | "The baby and the kids yes." |  |
| insurance | **private** |  | "She has insurance from her job" |  |
| infant_insurance | **medicaid** |  | "The baby and the kids yes." |  |
| employment | not stated | full_time; part_time |  | Employed but on leave; hours not said. |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | **yes** |  | "He has Down syndrome" |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "three girls" |  |
| risk_factors | **diabetes** |  | "Your A1c was 8.1." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **car** |  | "Her husband drives" |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hola. How is little Mateo doing?
I: She says he is six months, born in June. He has Down syndrome and the heart doctor in Seattle wants to see him again.
C: That's a long trip. How do you get there?
I: Her husband drives but loses a day of work. They also have three girls, 5, 8 and 14.
C: And how are you? Your A1c was 8.1.
I: She says she forgets the pills. She is tired, she does not sleep with the baby.
C: Is the family on Apple Health?
I: The baby and the kids yes. She has insurance from her job but she is on leave.
C: How is money?
I: Her husband makes 3,800, she was making 2,400 at the clinic before. Now nothing.
C: What would help?
I: Someone who helps with Mateo's appointments and therapies. And child care when she goes back in January.
```
