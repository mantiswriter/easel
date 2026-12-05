# AMB-14: Miscarriage, eviction notice, child support

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Spokane Valley
- Tests: English, pregnancy ended, eviction notice, other income
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

9 of 31 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **emotional_support, housing** | may also include: legal_help, money, social_connection | "Talking to someone." |  |
| pregnancy_status | **pregnancy_ended_no_birth** |  | "I'm so sorry about the miscarriage." |  |
| due_date | not stated |  |  |  |
| birth_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** |  | "My three, they're 8, 10 and 15." |  |
| children_ages | **8, 10, 15** |  | "they're 8, 10 and 15" |  |
| household_income_monthly | **3100** |  | "I work at a call center, 2,600." | Pay from work 2600 + other money 500. |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | **at_risk** |  | "I'm behind on rent, they gave me a notice." |  |
| rent_late_12mo | **yes** |  | "I'm behind on rent, they gave me a notice." |  |
| home_problems | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | not stated |  |  |  |
| employment | not stated | full_time; part_time |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | not stated | no |  | Not a current pregnancy; field may be left blank. |
| risk_factors | **hypertension** | may also include: perinatal_mental_health | "I'm back on lisinopril." |  |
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
C: I'm so sorry about the miscarriage. How are you doing?
P: Not good. It was at 11 weeks, October 1st. Everyone acts like I should be over it.
C: There's no timeline. How's your blood pressure been?
P: It's up. 150 something at home. I'm back on lisinopril.
C: Okay. Who's at home with you?
P: My three, they're 8, 10 and 15. Their dad pays some support, 500. I work at a call center, 2,600.
C: Is money tight?
P: Since I took time off, yeah. I'm behind on rent, they gave me a notice.
C: What would help?
P: Talking to someone. Maybe a group for, you know, loss. And help with the rent before we get kicked out.
```
