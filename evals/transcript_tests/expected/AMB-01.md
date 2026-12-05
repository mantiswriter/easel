# AMB-01: Somali, doubled up, high blood pressure

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Seattle (Rainier Valley)
- Tests: Somali, interpreter, doubled up, large family, women staff
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

16 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Somali** |  | "She prefers someone who speaks Somali" |  |
| help_wanted | **food, housing, baby_supplies** |  | "she asks if there is help with food and a place to live" |  |
| pregnancy_status | **pregnant** |  | "She is 31 weeks now." |  |
| due_date | **2027-02-05** |  | "She is 31 weeks now." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | not stated | "Her husband drives for a delivery app" | Staying with sister's family; whether they share food is unclear. |
| children_ages | **2, 5, 8, 11** |  | "ages 2, 5, 8 and 11" |  |
| income_earned_monthly | **1800** |  | "maybe 1,800 dollars a month" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated | often |  |  |
| hvs_food_ran_out | **often** |  | "often the food runs out before the end of the month" |  |
| financial_strain | not stated |  |  |  |
| housing_status | **doubled_up** |  | "She lives with her sister's family right now" |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | **no** | not stated | "With the children it is hard but she comes." |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid, snap** |  | "The EBT is not enough with the children." |  |
| insurance | **medicaid** |  | "You have Apple Health, right?" |  |
| infant_insurance | not stated |  |  |  |
| employment | not stated | not_working |  | Her own work is never discussed. |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "her four children" |  |
| risk_factors | **hypertension** | may also include: high_risk_pregnancy | "Your blood pressure is up again today, 142 over 92." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **public_transit** |  | "She takes the bus." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | **women_only_staff** |  | "and a woman" |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Thanks for waiting. The interpreter is on the line. How are you feeling this week?
I: She says she is tired. The baby is moving a lot. She is 31 weeks now.
C: Your blood pressure is up again today, 142 over 92. Are you taking the medicine?
I: She says yes, but sometimes she runs out before the pharmacy refills it.
C: Okay. Who is at home with you?
I: She lives with her sister's family right now. She and her four children, ages 2, 5, 8 and 11. She says they had to leave their apartment in August because the rent went up.
C: I'm sorry. Is it okay there for now?
I: She says it is crowded, eight people in two bedrooms, and her sister says they need to find their own place soon.
C: Is food ever tight?
I: She says often the food runs out before the end of the month. The EBT is not enough with the children.
C: Is anyone working?
I: Her husband drives for a delivery app, maybe 1,800 dollars a month. Not steady.
C: You have Apple Health, right?
I: Yes. And the children too.
C: Anything you need for the baby?
I: She says diapers and a car seat. And she asks if there is help with food and a place to live. She prefers someone who speaks Somali, and a woman.
C: We can do that. Do you get to appointments okay?
I: She takes the bus. With the children it is hard but she comes.
```
