# NEW-15: Not sure if pregnant again, 8-month-old at home

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Newport (Pend Oreille)
- Tests: English, pregnancy not sure, rural, propane bill, breastfeeding

14 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **utilities** | may also include: pregnancy_and_parenting_support | "Help with the propane bill." |  |
| pregnancy_status | **not_sure** | postpartum | "I really don't know if I'm pregnant or not." | She also had a baby in the last year, so postpartum is defensible. |
| due_date | not stated |  |  |  |
| birth_date | **2026-04-05** |  | "Your son is eight months now?" |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "He's at home with my husband." |  |
| children_ages | **0** |  | "No, just him." | An 8-month-old is age 0. |
| income_earned_monthly | **1800** | not_sure | "Maybe 1,800 a month?" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | **somewhat_hard** | very_hard; not stated | "Tight." |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated | no_heat |  | Behind on propane and getting cold; heat itself isn't said to be out. |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** | not stated | "Me and the baby, yes." |  |
| insurance | **medicaid** |  | "Me and the baby, yes." |  |
| infant_insurance | **medicaid** |  | "Me and the baby, yes." |  |
| employment | **not_working** |  | "No, I stay home with the baby." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | **yes** |  | "With nursing" |  |
| first_pregnancy | not stated | no |  |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | **Pend Oreille** |  | "We live way out past Newport" |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: So the urine test is negative, but it's early. If your period still hasn't come in a week, we'll do a blood test.
P: Okay. I really don't know if I'm pregnant or not. With nursing, my periods are all over the place.
C: That's common. Your son is eight months now?
P: Eight months, yeah. He's at home with my husband.
C: Any other kids?
P: No, just him.
C: How are things otherwise?
P: Tight. My husband's hours at the sawmill got cut to 24 a week. We're behind on propane, and it's getting cold.
C: Do you know about how much he's making now?
P: Maybe 1,800 a month? I'm not totally sure.
C: Are you both on Apple Health?
P: Me and the baby, yes. He has insurance from the mill.
C: And are you working?
P: No, I stay home with the baby. We live way out past Newport, there's no child care anyway.
C: What would help?
P: Help with the propane bill. And if I am pregnant again, I want to know what help there is.
```
