# NEW-06: Client declines income and immigration questions

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Ellensburg (Kittitas)
- Tests: English, declined answers, WIC request

14 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **food, baby_supplies** | may also include: pregnancy_and_parenting_support | "WIC, if I can get it. And diapers." |  |
| pregnancy_status | **pregnant** |  | "You're 33 weeks." |  |
| due_date | **2027-01-23** |  | "You're 33 weeks." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "My husband and my two boys." |  |
| children_ages | **3, 6** |  | "They're 3 and 6." |  |
| income_earned_monthly | **declined** |  | "I'd rather not say." |  |
| income_other_monthly | not stated | declined |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | **stable** |  | "We have an apartment in Ellensburg. It's fine." |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** | not stated | "Apple Health." |  |
| insurance | **medicaid** |  | "Apple Health." |  |
| infant_insurance | not stated |  |  |  |
| employment | **part_time** |  | "I work at the dining hall at Central, part time." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "my two boys" |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **declined** |  | "I'd rather not answer that one." |  |
| zip | not stated |  |  |  |
| county | **Kittitas** |  | "We have an apartment in Ellensburg." |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hi Rosa. You're 33 weeks. How are you feeling?
P: Big. Ready. My feet are swollen.
C: Your blood pressure is fine today, so that's good. I'd like to ask a few questions so we can connect you with programs. Is that okay?
P: Some of them.
C: Fair enough. Who lives with you?
P: My husband and my two boys. They're 3 and 6.
C: About how much does your household earn in a month?
P: I'd rather not say.
C: That's fine. Are you working?
P: I work at the dining hall at Central, part time.
C: Do you have insurance?
P: Apple Health.
C: Some programs ask about immigration status. It's completely optional.
P: I'd rather not answer that one.
C: No problem. Where are you living now?
P: We have an apartment in Ellensburg. It's fine.
C: What would you like help with?
P: WIC, if I can get it. And diapers.
```
