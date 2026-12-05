# NEW-07: Corrects her due date, income unknown, part-time boyfriend

**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.

- Visit date: 2026-12-05
- Setting (not given to Claude): Shelton (Mason)
- Tests: English, self-correction, ambiguous household, gig work, insurance unclear

12 of 38 fields have an answer; the rest should be "not stated".

| Field | Expected | Also right | Evidence in transcript | Note |
|---|---|---|---|---|
| language | **English** |  |  |  |
| help_wanted | **baby_supplies** |  | "I guess a car seat." |  |
| pregnancy_status | **pregnant** |  | "Remind me of your due date?" |  |
| due_date | **2027-04-02** |  | "April 2nd." | She corrects March 14 to April 2. March 14 is wrong. |
| birth_date | not stated |  |  |  |
| pregnancy_end_date | not stated |  |  |  |
| expected_babies | not stated |  |  |  |
| adults_in_household | **1** | 2; not stated | "Me and my daughter, she's 4." | Boyfriend stays half the week and doesn't share money. |
| children_ages | **4** |  | "she's 4" |  |
| income_earned_monthly | **not_sure** |  | "I honestly don't know what it adds up to." |  |
| income_other_monthly | not stated |  |  |  |
| hvs_worried_food | not stated |  |  |  |
| hvs_food_ran_out | not stated |  |  |  |
| financial_strain | not stated |  |  |  |
| housing_status | **doubled_up** | at_risk | "We're in a trailer behind my aunt's place" |  |
| rent_late_12mo | not stated |  |  |  |
| home_problems | not stated |  |  |  |
| transport_barrier | not stated |  |  |  |
| transport_barrier_daily | not stated |  |  |  |
| current_benefits | not stated |  |  |  |
| insurance | **not_sure** | medicaid | "I think it's Molina?" | Molina is an Apple Health plan, but she isn't sure. |
| infant_insurance | not stated |  |  |  |
| employment | **self_employed** | part_time | "I do DoorDash when I can get a sitter." |  |
| hours_worked_last_12mo | not stated |  |  |  |
| pfml_self_employed_opt_in | not stated |  |  |  |
| child_special_health_needs | not stated |  |  |  |
| breastfeeding | not stated |  |  |  |
| first_pregnancy | **no** |  | "my daughter, she's 4" |  |
| risk_factors | not stated |  |  |  |
| age | not stated |  |  |  |
| minor_lives_with_parents | not stated |  |  |  |
| immigration_status | not stated |  |  |  |
| zip | not stated |  |  |  |
| county | **Mason** |  | "outside Shelton" |  |
| transport | not stated |  |  |  |
| lgbtq_affirming | not stated |  |  |  |
| safety | not stated |  |  |  |
| followup_preference | not stated |  |  |  |

## Transcript

```
C: Hi Brittany. Remind me of your due date?
P: March 14th. Wait, no. They moved it after the ultrasound. April 2nd.
C: Okay, April 2nd. Who's living with you right now?
P: Me and my daughter, she's 4. My boyfriend stays over sometimes. Like half the week. He doesn't really pay for stuff though.
C: Are you working?
P: I do DoorDash when I can get a sitter. It really depends. Some weeks a few hundred, some weeks nothing. I honestly don't know what it adds up to.
C: What insurance do you have?
P: I think it's Molina? I have a card somewhere.
C: How about where you live?
P: We're in a trailer behind my aunt's place outside Shelton. She says we can stay till spring, then we'll see.
C: Food okay?
P: We get by. Sometimes my aunt feeds us.
C: Anything you want help with?
P: I guess a car seat. My daughter's is too small now, and the baby needs one too.
```
