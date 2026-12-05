# AMB-04: Rural postpartum depression, electric bill

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Omak (rural Okanogan)
- Tests: English, postpartum, depression, rural, utilities
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

11 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **emotional_support** | may also include: utilities | "If someone could do it on the phone, maybe." |  |
| pregnancy_status | **postpartum** |  | "She's five months now?" |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-06-25** |  | "Born in late June." | 'Late June': any date in the last week of June is right. |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "My husband, the baby, and our other three" |  |
| children_ages | **0, 3, 7, 10** |  | "they're 3, 7 and 10" |  |
| income_earned_monthly | **3400** |  | "about 3,400 a month" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** |  | "The kids do." |  |
| insurance | not stated | medicaid; not_sure |  | 'I had it for pregnancy' doesn't say whether she has it now. |
| infant_insurance | **medicaid** | not stated | "The kids do." |  |
| employment | not stated | not_working |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "our other three" |  |
| risk_factors | **perinatal_mental_health** |  | "Your screening score today is 17" |  |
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
C: How have you been since the baby? She's five months now?
P: Five months, yeah. Born in late June. I'm... not great. I cry a lot. I don't really want to do anything.
C: Thank you for telling me. Your screening score today is 17, that's in the range where we want to get you support. Any thoughts of hurting yourself?
P: No. No, nothing like that. I just feel heavy.
C: Okay. Who's at home?
P: My husband, the baby, and our other three, they're 3, 7 and 10. He works at the mill, about 3,400 a month.
C: Is there anything stressing you on top of this?
P: The electric bill. We heat with electric and it was 380 last month. We're behind.
C: That's a lot. Have you got Apple Health?
P: The kids do. I had it for pregnancy.
C: Would you be open to talking to someone? There aren't many counselors up here.
P: I can't drive to Wenatchee every week. If someone could do it on the phone, maybe. Or video, but our internet is bad.
C: Okay, phone it is.
```
