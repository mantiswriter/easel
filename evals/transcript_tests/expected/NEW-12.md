# NEW-12: Two jobs, lives with parents, US citizen, formula

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Othello (Adams)
- Tests: English, multiple jobs, multigenerational, US citizen, formula feeding

15 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** | Spanish |  | The visit is in English; the clinician only greets her in Spanish. |
| help_wanted | **childcare, baby_supplies** | may also include: food | "Child care, so my mom can rest. And formula" |  |
| pregnancy_status | **postpartum** |  | "Ten weeks already!" |  |
| due_date | not stated |  |  |  |
| birth_date | **2026-09-26** |  | "Ten weeks already!" |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **3** |  | "I live with my parents here in Othello." |  |
| children_ages | **0** |  | "How is Sofía?" |  |
| income_earned_monthly | **5700** | 5300 | "Me, about 2,300 a month from both." | 2,300 + 3,000 + 400 (mom's cash child care is work). |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | **medicaid** | not stated | "Apple Health for both." |  |
| insurance | **medicaid** |  | "Apple Health for both." |  |
| infant_insurance | **medicaid** |  | "Apple Health for both." |  |
| employment | **multiple_jobs** |  | "I have two jobs." |  |
| hours_worked_last_12mo | **1700** |  | "Cashier at the grocery, 20 hours, and I clean offices at night, 15 hours." | 35 hours a week less some weeks of leave; 1,610 to 1,820 is right. |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | **no** |  | "She's on formula now" |  |
| first_pregnancy | not stated | yes |  |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | **us_citizen** |  | "I was born in Moses Lake" |  |
| zip | not stated |  |  |  |
| county | **Adams** |  | "here in Othello" |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hola, Lucía. How is Sofía? Ten weeks already!
P: She's great. Sleeping better. She's on formula now, I couldn't keep breastfeeding with work.
C: You went back to work already?
P: At six weeks. I have two jobs. Cashier at the grocery, 20 hours, and I clean offices at night, 15 hours. Both for over a year.
C: That's a lot. Who watches Sofía?
P: My mom, when she's not at work. I live with my parents here in Othello.
C: What do you earn, more or less?
P: Me, about 2,300 a month from both. My dad works at the potato plant, maybe 3,000. My mom watches kids for neighbors, cash, like 400.
C: Insurance for you and the baby?
P: Apple Health for both. I was born in Moses Lake, so no problems with papers.
C: Good. What would help?
P: Child care, so my mom can rest. And formula, it's so expensive.
```
