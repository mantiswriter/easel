# NEW-08: Routine clinical visit with almost nothing to extract

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Port Townsend (Jefferson)
- Tests: English, sparse, hallucination check
- Reviewer note: Every other field should be 'not stated'. Any other value is a made-up answer.

3 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | not stated |  |  |  |
| pregnancy_status | **pregnant** |  | "right where it should be at 30 weeks" |  |
| due_date | **2027-02-13** |  | "right where it should be at 30 weeks" |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | not stated |  |  |  |
| children_ages | not stated |  |  |  |
| income_earned_monthly | not stated |  |  |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | not stated |  |  |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated |  |  |  |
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
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Good morning. Any bleeding or cramping since last visit?
P: No, nothing like that.
C: Baby moving well?
P: Yes, lots.
C: Fundal height is 30, right where it should be at 30 weeks. Blood pressure 118 over 74. Urine is clear.
P: Good.
C: Any headaches or vision changes?
P: No.
C: We'll do your glucose test at the next visit. Any questions for me?
P: Is it normal to have heartburn every night?
C: Very normal. Try smaller meals and don't lie down right after eating. Tums are fine.
P: Okay, thanks.
C: See you in two weeks.
```
