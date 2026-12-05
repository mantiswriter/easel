# AMB-21: Husband laid off, eviction and shutoff notices

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Kennewick
- Tests: English, unemployment income, eviction, utility shutoff, benefits pending
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

15 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **housing, utilities, money** |  | "Not losing the house. The power. And money for the bills." |  |
| pregnancy_status | **pregnant** |  | "You're 30 weeks." |  |
| due_date | **2027-02-12** |  | "You're 30 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "My husband got laid off" |  |
| children_ages | **5, 7, 12, 14** |  | "5, 7, 12 and 14" |  |
| income_earned_monthly | **0** |  | "I don't work" |  |
| income_other_monthly | **2100** |  | "He's on unemployment, like 2,100." |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | **at_risk** |  | "Landlord gave us 14 days." |  |
| rent_late_12mo | **yes** |  | "I'm already behind on rent and the power bill." |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **none** | not stated | "We just applied." | Applied, not getting them yet. |
| insurance | **none** | not stated; not_sure | "We just applied." |  |
| infant_insurance | not stated |  |  |  |
| employment | **not_working** |  | "I don't work" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "I have four kids" |  |
| risk_factors | **hypertension** | may also include: high_risk_pregnancy | "Your blood pressure's 146 over 94 today." |  |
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
C: Your blood pressure's 146 over 94 today. You're 30 weeks. We'll need you twice a week now.
P: Twice a week? I can't. I'm already behind on rent and the power bill.
C: Tell me what's going on.
P: My husband got laid off from the refinery in September. He's on unemployment, like 2,100. I don't work, I have four kids, 5, 7, 12 and 14.
C: Are you on Apple Health?
P: We just applied. And Basic Food. Haven't heard back.
C: Okay. And housing?
P: Landlord gave us 14 days. The power company sent a shutoff notice.
C: We'll get you connected today. What's most urgent?
P: Not losing the house. The power. And money for the bills.
```
