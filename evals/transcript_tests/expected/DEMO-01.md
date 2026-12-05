# DEMO-01: Spanish interpreter, pregnant, rent behind, mood

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Tacoma (Hilltop)
- Tests: Spanish, pregnant, housing at risk, due date from weeks
- Transcript from: web/demo/samples/DEMO-01.json (PR 14)

18 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **Spanish** |  | "The Spanish interpreter is on the line." |  |
| help_wanted | **food, childcare, time_off_work, health_coverage** |  | "She says help with food, and someone to watch her son" |  |
| pregnancy_status | **pregnant** |  | "You're 24 weeks today." |  |
| due_date | **2027-03-27** |  | "You're 24 weeks today." | Computed: visit date + 16 weeks. |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** |  | "She lives with her partner and their son." |  |
| children_ages | **3** |  | "He is 3." |  |
| income_earned_monthly | **4000** |  | "He makes around 2,900 a month." | 2,900 + 1,100. |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated | sometimes |  | Only running out is said; worry is not asked. |
| hvs_food_ran_out | **sometimes** |  | "sometimes the food runs out before payday" |  |
| financial_strain | not stated | very_hard; somewhat_hard |  | Strain is clear (rent behind, worries about money) but she isn't asked how hard. |
| housing_status | **at_risk** |  | "they are one month behind. The landlord sent a letter." |  |
| rent_late_12mo | **yes** |  | "they are one month behind" |  |
| home_problems | not stated |  |  |  |
| transport_barrier | **yes** |  | "She missed the appointment last month because the bus didn't come" |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **none** |  | "She has no insurance right now." |  |
| infant_insurance | not stated |  |  |  |
| employment | **part_time** |  | "She works part time at a warehouse" |  |
| hours_worked_last_12mo | **1300** |  | "about 25 hours a week" | 25 x 52; she has worked there almost two years. |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "this is your second baby" |  |
| risk_factors | **perinatal_mental_health** |  | "she worries a lot about money and the baby, and she can't sleep" |  |
| age | **27** |  | "She says 27." |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | **public_transit** |  | "She takes the bus." |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hi Daniela, good to see you. The Spanish interpreter is on the line. How are you feeling?
I: She says she is okay. Tired. The baby kicks a lot at night.
C: That's a good sign. You're 24 weeks today. Everything measures right on track.
I: She says that is good news. She was worried.
C: Tell me about home. Who lives with you?
I: She lives with her partner and their son. He is 3.
C: And is anyone working right now?
I: Her partner does construction. He makes around 2,900 a month. She works part time at a warehouse, about 25 hours a week, about 1,100 a month. She has been there almost two years.
C: Does your job give you health insurance?
I: She says no. She has no insurance right now. She paid cash for the first visit.
C: Okay, we can help with that.
I: She says yes please. She wants insurance for her and the baby.
C: Is food ever tight at home?
I: She says sometimes the food runs out before payday, and they have to wait.
C: How about your rent?
I: She says the rent went up in October and they are one month behind. The landlord sent a letter.
C: I'm sorry. How do you get to your visits?
I: She takes the bus. She missed the appointment last month because the bus didn't come and she had her son with her.
C: How are you doing in your mood? Sleep, worry?
I: She says she worries a lot about money and the baby, and she can't sleep. She cries sometimes.
C: Thank you for telling me. Is there anything you'd like help with today?
I: She says help with food, and someone to watch her son when she goes back to work. And she wants to know if she can take time off when the baby comes without losing her job.
C: We can look at all of that. How old are you now, Daniela?
I: She says 27.
C: And this is your second baby, right?
I: Yes, second.
```
