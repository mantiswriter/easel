# AMB-05: Same-sex couple, freelance, paid leave unsure

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-04
- Setting (not given to Claude): Tacoma
- Tests: English, support person speaks, self-employed, LGBTQ+ affirming
- Transcript from: evals/benchmark_unite_us/cases_src.py (PR 12)

12 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **pregnancy_and_parenting_support** | may also include: time_off_work, emotional_support | "We want a birth class and maybe a doula" |  |
| pregnancy_status | **pregnant** |  | "Twenty weeks Tuesday." |  |
| due_date | **2027-04-23** |  | "Due in late April." |  |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **2** | not stated | "this is my wife, Sam" |  |
| children_ages | not stated |  |  |  |
| income_earned_monthly | **7500** |  | "about 7,500 a month between us" |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | **not_hard** | not stated | "We're okay money-wise" |  |
| housing_status | not stated |  |  |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **private** |  | "I'm on Sam's plan through her job at the port." |  |
| infant_insurance | not stated |  |  |  |
| employment | **self_employed** |  | "I'm a freelance designer" |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | **not_sure** | not stated | "I don't know if I can get paid leave." |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | not stated |  |  |  |
| risk_factors | **perinatal_mental_health** |  | "Anxiety, yeah." |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | not stated |  |  |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | **required** | preferred | "where we don't have to explain ourselves" |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hi, and welcome, both of you. Who do we have here?
P: I'm Jess, and this is my wife, Sam. Sam's my support person today.
C: Great to meet you, Sam. Jess, you're about 20 weeks?
P: Twenty weeks Tuesday. Due in late April.
C: How are things going?
P: Physically fine. Emotionally it's a lot. We had a really bad experience at our last clinic. The front desk kept asking where the father was.
C: I'm sorry. That shouldn't happen. We'll make sure your chart says what you want.
S: We want a birth class and maybe a doula where we don't have to explain ourselves.
C: Understood. How about insurance and work?
P: I'm on Sam's plan through her job at the port. We're okay money-wise, about 7,500 a month between us. Sam's leave is figured out but I'm a freelance designer.
C: Have you thought about leave for yourself?
P: That's the thing. I don't know if I can get paid leave.
C: Any history of anxiety or depression?
P: Anxiety, yeah. I've been seeing a therapist but she's not perinatal.
```
