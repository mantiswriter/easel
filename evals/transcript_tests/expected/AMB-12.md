# AMB-12: Recovery, two buses, rents a room

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Aberdeen (Grays Harbor)
- Tests: English, substance use recovery, cash work, food runs out
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

14 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **transportation, food, emotional_support** | may also include: social_connection | "A ride to these appointments. Food." |  |
| pregnancy_status | **pregnant** |  | "You're 18 weeks now." |  |
| due_date | **2027-05-07** |  | "You're 18 weeks now." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** |  | "Just us three." |  |
| children_ages | **7, 9** |  | "They're 7 and 9" |  |
| income_earned_monthly | **900** |  | "maybe 900 a month" |  |
| income_other_monthly | not stated | 0 |  |  |
| hvs_worried_food | not stated | sometimes |  |  |
| hvs_food_ran_out | **sometimes** |  | "Sometimes it runs out." |  |
| financial_strain | not stated |  |  |  |
| housing_status | **stable** | doubled_up | "I rent a room in a house." |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated | yes |  | 'I almost didn't make it' is not a missed visit. |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **snap** |  | "I get Basic Food, 600" |  |
| insurance | not stated |  |  |  |
| infant_insurance | not stated |  |  |  |
| employment | **self_employed** | part_time | "I clean houses, cash" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "How are the boys?" |  |
| risk_factors | **substance_use** |  | "How's the Suboxone going?" |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **public_transit** |  | "Walked to the bus, two buses." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: How's the Suboxone going?
P: Good. Eleven months clean. I'm not going back.
C: That's huge. You're 18 weeks now. How are the boys?
P: They're 7 and 9, they're with me. Their dad's gone.
C: Who else is at home?
P: Just us three. I rent a room in a house.
C: Do you have enough food?
P: Sometimes it runs out. I get Basic Food, 600, it doesn't last.
C: Work?
P: I clean houses, cash, maybe 900 a month.
C: How did you get here today?
P: Walked to the bus, two buses. My car got repo'd. I almost didn't make it.
C: What can we help with?
P: A ride to these appointments. Food. And honestly someone to talk to who gets it, a mom in recovery or something.
```
