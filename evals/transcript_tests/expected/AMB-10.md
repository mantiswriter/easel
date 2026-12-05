# AMB-10: Fled violence, motel, newborn

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Seattle (Central District)
- Tests: English, DV / safety, hotel or motel, confidential address
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

15 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **housing, emotional_support** |  | "Somewhere safe to stay that he can't find." |  |
| pregnancy_status | **postpartum** |  | "Born September 10th." |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-09-10** |  | "Born September 10th." |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** |  | "me and the kids" |  |
| children_ages | **0, 4** |  | "And my son is 4." |  |
| income_earned_monthly | **0** |  | "but I stopped when I left" |  |
| income_other_monthly | not stated | 0 |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated | very_hard; somewhat_hard |  |  |
| housing_status | **hotel_motel** |  | "We're at a motel on Aurora" |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** |  | "Yes, me and both kids." |  |
| insurance | **medicaid** |  | "Yes, me and both kids." |  |
| infant_insurance | **medicaid** |  | "Yes, me and both kids." |  |
| employment | **not_working** |  | "but I stopped when I left" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "my son is 4" |  |
| risk_factors | **intimate_partner_violence** | may also include: perinatal_mental_health | "It was bad in October. That's when I left." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated | King |  | Aurora (Avenue) suggests Seattle but the city isn't named. |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | **confidential_address** | not stated | "Somewhere safe to stay that he can't find." |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Before we start, is it safe to talk right now?
P: Yeah. He doesn't know where I am. We're at a motel on Aurora, me and the kids.
C: I'm glad you're here. Your baby is about three months?
P: Three months on the 10th. Born September 10th. And my son is 4.
C: Are you hurt anywhere?
P: Not now. It was bad in October. That's when I left.
C: Thank you for trusting me. How are you paying for the motel?
P: My last check from the job, but that's almost gone. I was working at a daycare, about 2,000 a month, but I stopped when I left.
C: Do you have Apple Health?
P: Yes, me and both kids.
C: What do you need most?
P: Somewhere safe to stay that he can't find. And I don't sleep, I keep thinking about it. I need to talk to someone.
C: We'll keep your address out of anything we send.
```
