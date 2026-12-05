# AMB-22: Deaf mom, ASL, SSI, internet shut off

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Port Angeles
- Tests: ASL, disability (Deaf), SSI, accessibility needs
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

9 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **ASL** | American Sign Language | "with ASL interpreter on video" |  |
| help_wanted | **food, phone_internet** |  | "Food and internet." |  |
| pregnancy_status | **postpartum** |  | "Born March 2nd." |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-03-02** |  | "Born March 2nd." |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** |  | "Me, the baby, and my twins" |  |
| children_ages | **0, 6, 6** |  | "my twins, they're 6" |  |
| income_earned_monthly | not stated | 0 |  |  |
| income_other_monthly | **1350** |  | "I get SSI, 950." | 400 support + 950 SSI. |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **ssi** |  | "I get SSI, 950." |  |
| insurance | not stated |  |  |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated |  |  |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "my twins" |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated | text |  |  |

## Transcript

```
C: (typed on screen, with ASL interpreter on video) Hi Rachel. How is the baby?
P: (signed, voiced by interpreter) He's 9 months. Born March 2nd. Busy, crawling everywhere.
C: Great. And you? Any concerns?
P: Money for food. We use the food bank but the hours are bad for me, and I can't call them, they don't answer texts.
C: Who's at home?
P: Me, the baby, and my twins, they're 6. Their dad helps a bit, 400 a month. I get SSI, 950.
C: Do you have a phone?
P: My video phone stopped working, the internet got shut off. I need internet for VRS. That's how I call anyone.
C: Okay. What should we work on?
P: Food and internet. Anywhere I go needs to text or have an ASL interpreter.
```
