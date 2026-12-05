# Run 3: needs-first survey, follow-ups, 18 programs

**All personas are synthetic.** Run 3 is new code in [`v3/`](v3/), with 100 new personas (seed 20261206, `evals/personas/synthetic_wa_personas_run3_100.csv`). Runs 1 and 2 below are unchanged. Results hash: `bcd55002d68cf4fa`.

Run 3 applies what navigator interviews taught us. The interview summary itself is **not** in the repo because it names real people. Only the design lessons are used here.

## What changed between run 2 and run 3

| | Run 2 | Run 3 |
|---|---|---|
| Programs | 14 | 18. Added **Working Connections Child Care**, **Apple Health rides (NEMT)**, **housing help through county coordinated entry**, and **Children with Special Health Care Needs** coordinators. Sources in [`v3/SOURCES_RUN3.md`](v3/SOURCES_RUN3.md). |
| Survey | eligibility questions only | A written survey ([`v3/SURVEY_V3.md`](v3/SURVEY_V3.md), from `survey_v3.json`) that opens with consent and "What would you like help with?". It adds the 2 Hunger Vital Sign food items (cited, adapted to spoken form), a ride question, a child health question, and every question has "why we ask" and "Prefer not to answer". |
| Housing | stable / at risk / homeless | Own place, at risk, **staying with family or friends because I can't afford my own place (doubled-up)**, shelter, hotel/motel, no steady place. Doubled-up counts as homeless for Early Head Start under the McKinney-Vento definition the Head Start FAQ uses. |
| "Prefer not to answer" | treated like missing info | A new **declined** status. The tool doesn't ask again and doesn't count it as a gap. |
| Results | a long action plan | **Top 3 next steps**, ranked by what the client asked for, then by how sure the result is. The rest go under "also available". The top 3 are spread across the client's needs. |
| Follow-up | none | A dated **navigator follow-up schedule**: check on waitlist programs after 2 weeks, ask missing questions after 1 week, and dated events (PFML claim 30 days before the due date, add the baby to Apple Health, re-screen after birth, coverage ending, bonding leave closing). |
| Client text | none | A short text with the top 3 and an official consumer page for each. |
| Personas | random plus near-threshold | 25 of the 100 now match the families the navigators described: **age 30 to 42, 3 to 5 kids, mostly one income, many doubled-up, 70% with a chronic condition**. |

## What run 3 tells us

**1. The families navigators described qualify for much more, and the new programs reach them.** The 25 interview-profile personas average **8.7 programs they can act on** versus 5.5 for the 63 random personas. Housing help fits 15 of 25 versus 7 of 63. These are the households most likely to be missed by a form that asks only about income.

**2. Doubled-up housing is the single most valuable new answer.** 16 personas live with family or friends because they can't afford their own place. All 16 get Early Head Start as a likely fit through the homeless rule, with no income test. A "homeless: yes/no" question would have missed every one of them. One caveat: the Head Start FAQ doesn't say how this applies to *expectant* families, so those results carry the flag `expectant_family_homeless_rule_unverified`.

**3. Child care is the need people ask for most, and the hardest to meet.** 36 personas picked child care, more than any other need. Working Connections fits 39 personas now or later. But **14 people who asked for child care get no child-care program**. 11 of them are above both income lines (60% of state median income for WCCC, 130% FPL for Early Head Start), at 236–491% FPL. The navigator needs a non-subsidy child-care referral for this group, which we haven't sourced yet.

**4. The needs question changes the order, never the answer.** Scrambling every persona's needs and preferences changed **0 eligibility statuses** but changed the top 3 for **76 personas**. Spreading the top 3 across needs means 55 of 57 personas get a step for as many of their asked needs as can fit in 3, up from 46 with plain score order. For example, SYN3-WA-083 asked for housing, money, child care and baby supplies. Their top 3 are now WIC, Working Connections and housing help, instead of two child-care programs.

**5. Food need is hidden unless you screen for it.** Only 18 personas asked for food help, but the Hunger Vital Sign was positive for **52**. 37 people had a food need that only the screener found. Rides were similar but smaller (4 asked, 5 more found by the ride question).

**6. Follow-ups stay short.** Each persona gets 2.1 follow-ups on average (max 5). Contact checks are made only for top-3 programs with a waitlist, because the interviews said too many contacts make families drop off. The most common follow-ups are dated: re-screen after birth (46), prepare the PFML claim (26) and check Apple Health approval (20).

**7. The survey is longer but reads easily.** A navigator asks **15.3 of 27 questions** on average (10 to 18), up from 10.6 of 22 in run 2. About 3.3 of these are the new needs questions. The rest is mostly because the 4 new programs need child health and work answers. This is above the interview target of about 14. The second food question is skipped if the first is already positive, because either answer makes the screen positive. The text reads at about **grade 3** overall, and no question is above grade 8 (Flesch-Kincaid, approximate).

**8. "Prefer not to answer" is used, and respected.** 15 personas declined something, which affected 33 decisions. Those show as *declined*, not as missing, and the tool never asks again. Missing info still affects 26 personas (28 in run 2). The most common gaps are income, household and children's health needs.

**9. Questions that still never change a result:** age, risk factors, number of expected babies and breastfeeding were skipped for all 100. Immigration was needed for 32. These still help with flags and the explanation, so they move to the optional end of the survey.

## What's still unsettled (run 3)

- **Expectant families and the homeless rule** for Early Head Start: needs the Head Start performance standards or a DCYF answer.
- **WCCC for students:** approved-activity rules for school weren't read in detail, so students are flagged rather than decided.
- **NEMT:** the WAC says Apple Health pays for rides, but the HCA consumer page couldn't be read, so how to book a ride isn't sourced.
- **Validated wording:** PRAPARE's housing and transportation items need NACHC to be notified before use. We wrote our own instead. If the team wants the exact items, someone should email NACHC first.
- **Translations:** each question has a stable id for translation, but no translation is included. Translations need a qualified translator.
- **Contract changes for Lanes B and C:** `help_wanted`, the Hunger Vital Sign items, the new housing values, the `declined` status, top 3 and follow-ups aren't in `schema/` or `docs/api.md` yet. Those need their own docs PR, agreed with Lanes B and C.

---

# Run 2: 14 programs, 100 new personas, better workflow

**All personas are synthetic.** Run 2 is new code in [`v2/`](v2/). It uses a new set of 100 personas (seed 20261205, `evals/personas/synthetic_wa_personas_run2_100.csv`). Run 1 below is unchanged. Results hash: `4e84d9f59f6cbcde`.

## What changed between run 1 and run 2

| | Run 1 | Run 2 |
|---|---|---|
| Programs | 5 government programs | 14 programs. Added: Apple Health for Kids, Pregnant Women Assistance, TANF, Lifeline, LIHEAP, Early Head Start, Nurse-Family Partnership, Perinatal Support Washington, WA Diaper Program. Food banks and the WithinReach hotline appear as resources everyone gets. |
| Sources | PR #5 | PR #5 plus 16 sources checked today, listed in [`v2/SOURCES_RUN2.md`](v2/SOURCES_RUN2.md). Six programs were considered and left out, with reasons (Working Connections Child Care, DCYF home visiting, Early ECEAP, Planned Parenthood/Healthy Start/doula programs, WA 211). |
| Statuses | now / later / missing info / needs review / not eligible | Adds **likely fit (contact to confirm)** for programs that are nonprofit, funding-limited or limited by open slots. These are never shown as a hard "eligible". |
| Pregnancy | pregnant / postpartum / not pregnant | Adds **pregnancy ended without a birth** (with an end date) and **not sure** |
| Household | a single `household_size` | Adults, children's ages and expected babies are collected separately. Each program counts the household its own way (Apple Health and WIC count the unborn child, Basic Food doesn't). If income is low enough that household size can't change the answer, the question is skipped. |
| New questions | none | Breastfeeding, self-employed PFML opt-in, baby's insurance, whether a minor lives with parents, housing status, earned vs. other income, and how sure the client is about income |
| Workflow | results only | Each persona gets an **action plan**: apply for Apple Health first (and what that unlocks), apply now, plan ahead, contact to confirm, ask a specialist, which question to ask next, double-check income near a line, and resources everyone gets |
| Question flow | all questions asked | **Skip logic** asks a question only if some answer to it could change a result, given the answers so far. Immigration status is asked last and is optional. |

## What run 2 tells us

**1. The added programs mostly deepen help for people already covered rather than reaching new people.** The 77 personas who qualify for at least one of the original five programs pick up **3.5 more programs on average** (not counting the peer-support line, which is open to everyone). Lifeline, LIHEAP, Early Head Start, diapers and TANF all use income lines at or below 200% FPL, so they reach the same households. Of the 23 personas with nothing from the original five, **11 now get a real program, and all 11 get it through Apple Health for Kids.** That's because the baby's coverage goes up to 317% FPL with a small premium, a far higher line than the parent's 215%. The other 12 get only the open resources: Perinatal Support Washington, food banks and the hotline.

**2. Coverage for the baby is the best way to close the gap.** Apple Health for Kids is now or later for 73 personas. For 21 of them it starts at birth. It also settles the run-1 question about First Steps Infant Case Management: a parent over the income line can get it through the baby's Apple Health.

**3. Adding "pregnancy ended" recovers people who were invisible in run 1.** 8 personas had a pregnancy end without a birth. Run 1 would have filed them as "not pregnant" with nothing. In run 2 they can get 12 months of after-pregnancy Apple Health, 6 months of WIC, and Perinatal Support Washington as a priority referral. SYN2-WA-026 qualifies for Apple Health, WIC, Basic Food and Lifeline.

**4. Nonprofits need their own status.** Some programs depend on open slots, funding or discretion: Early Head Start (43), LIHEAP (30), Diapers (53), NFP (9), TANF (9). Showing them as "likely fit, contact to confirm" keeps the hard "eligible now" list trustworthy. NFP publishes "first-time, ≤28 weeks, income requirement" but no income line, so 6 first-time parents above the Apple Health line come out as *needs review*.

**5. Skip logic halves the form.** On average a navigator asks **10.6 of 22 eligibility questions** (8 to 13), and the 6 fit-preference questions are optional. Assuming every later answer were known would still give 10.6, so asking in order costs nothing. Questions that never changed a result in this sample: **age, breastfeeding, risk factors and number of expected babies**. They're still useful for ranking, flags and the explanation, but they don't need to be asked up front. **Immigration status was needed for only 33 of 100**, and only for Basic Food, PWA and TANF.

**6. Missing info dropped.** Personas with a missing result in the original five fell from 44 in run 1 to 27 in run 2. The rates of "not sure" answers were similar by design, so most of the drop comes from three changes: the household split, the self-employed opt-in question, and skipping household size when it doesn't matter. These are different personas, so read the drop as directional.

**7. Cliffs got denser.** With 14 programs there are more income lines. 29 personas are within 5% of at least one line, most often Basic Food's 200% (11) and LIHEAP's 150% (9). Moving income by ±$100 changed results in 14 persona-moves. The action plan now says "double-check income" when a result is near a line.

**8. Fit preferences changed 0 of 1,400 decisions.** Results are deterministic.

## What's still unsettled (run 2)

- **TANF:** the basic rule ("needy family with a child") wasn't read, so TANF is screened only on earned income and shown as *likely fit*. PWA also needs its resource limit and unearned-income rules.
- **LIHEAP** uses *net* income and we only have gross, so 58 "not eligible" results may be too strict near the line. Early Head Start's household-counting rule is assumed.
- **Lifeline at 135% FPL and EHS at 100%/130%** use dollar amounts we computed ourselves (`derived_*` flags) rather than a published table.
- **Working Connections Child Care** stays out until we save DCYF's 60% SMI dollar table (effective 2026-10-01).
- **Run-2 demo picks:**
  - SYN2-WA-004: pregnant, homeless, 190% FPL. Apple Health unlocks WIC, First Steps and Lifeline, and Early Head Start applies because they're homeless.
  - SYN2-WA-005: postpartum, 92% FPL. 10 programs, which shows the "depth" pattern.
  - SYN2-WA-026: pregnancy loss.
  - SYN2-WA-009: 275% FPL, where only the baby's coverage applies.

---

# Run 1: what 100 synthetic personas tell us

**All personas are synthetic.** They were generated by a seeded script and describe no real person. Results come from a prototype rules evaluator (`prototype_engine.py`) using the thresholds verified in PR #5, including its Basic Food categorical-eligibility (200% FPL) table, plus one source checked for this experiment (listed at the end). Nothing here is a benefits determination.

Run date 2026-12-04. Result hash `e12581454717e652`; the same seed gives the same hash every run.

## The sample

100 Washington personas: 65 pregnant, 27 postpartum, 8 not pregnant. 18 are under 20 (10 are minors), 7 are undocumented and 12 chose "prefer not to say" for immigration status. Income runs from $0 to about 6x the poverty line. 15 personas were deliberately placed within 4% of an income line to test cliffs (column `_stratum`). About 1 in 10 has a gap in income, hours, household size, due date or ZIP, as a navigator would see.

## Results at a glance (baseline rules)

| Program | Now | Later | Missing info | Needs review | Not eligible |
|---|---|---|---|---|---|
| Apple Health pregnancy / after-pregnancy | 52 | 0 | 9 | 0 | 39 |
| WIC | 57 | 4 | 16 | 0 | 23 |
| Basic Food | 33 | 0 | 20 | 6 | 41 |
| Paid Family & Medical Leave | 3 | 28 | 22 | 0 | 47 |
| First Steps (MSS/ICM) | 27 | 25 | 9 | 5 | 34 |

- 35 personas qualify for nothing *today*. 11 of them do have something *later*, which leaves 24 with nothing now or later.
- 45 personas have at least one "eligible later" result. 44 have at least one "missing info" result.
- Fit preferences (language, transport, religion, LGBTQ-affirming, diet, safety) changed 0 of 500 decisions when scrambled, as intended.

## 1. "Eligible later" matters as much as "now"

Almost half the personas have a later result, and it comes from two mechanisms:

- **Apple Health unlocks other programs.** 25 personas qualify for Apple Health but aren't enrolled (14 uninsured, 9 privately insured). First Steps requires Apple Health, and WIC treats Medicaid enrollment as proof of income. So for 25 personas, "apply for Apple Health" is the single action that turns WIC and/or First Steps from later into now. The results screen should show this as a "do this first" step rather than as three separate rows.
- **Paid leave starts at birth.** 28 pregnant personas have PFML from their due date, and 7 of those only get there because the hours they are working now push them past 820 before the baby arrives (`projected_hours`).

## 2. Who falls through the gaps

The 24 personas with nothing now or later fall into five groups:

| Group | Count | Why |
|---|---|---|
| Not pregnant | 6 | No field records a pregnancy that ended without a live birth (after-pregnancy coverage still applies), and children's ages aren't collected (WIC covers kids under 5). Some of these are intake gaps, not true ineligibility. |
| Income 215–300% FPL | 6 | The "missing middle": just over Apple Health and WIC, with too few work hours for PFML (students, part-time, recently stopped working). |
| Income over 300% FPL | 6 | Expected. They were mostly not working enough hours for PFML. |
| Postpartum past 12 months | 3 | After-pregnancy coverage, bonding leave and infant case management all close around the baby's first birthday. 10 of 27 postpartum personas were past that point. A navigator who sees someone at month 10 should hear "apply now". |
| Blocked by missing info | 3 | A single unanswered income question hides every program. |

Undocumented personas did better than expected. Of 7, 3 qualify for Apple Health now (2 more are over income or missing income) and 5 for WIC, because neither checks immigration status for pregnancy. Basic Food is where immigration status bites.

## 3. Cliff effects

- Moving income by just ±$100 a month changed decisions for **8 of 90** personas with known income.
- **The Apple Health line is the big cliff.** WIC (via adjunctive eligibility) and First Steps both chain off Apple Health, so one dollar over the 215% line can remove two or three programs at once. That happened for 5 of the 8.
- Income ladder for a pregnant, uninsured citizen working full time in a household of 3 (counting the unborn child):

| Monthly income | Now | Later |
|---|---|---|
| $0–3,600 | Apple Health, WIC, Basic Food | PFML, First Steps |
| $3,610 | Apple Health, WIC (Basic Food drops at 200% for a SNAP household of 2, which doesn't count the unborn child) | PFML, First Steps |
| $4,220 | Apple Health | WIC (via Apple Health), PFML, First Steps |
| $4,900 | nothing | PFML only |

The product should flag results within about 5% of a line as "borderline" and show the line and the source date.

## 4. Which inputs drive results

We blanked one field at a time and counted changed decisions out of 500:

| Field | Decisions changed |
|---|---|
| pregnancy_status | 243 |
| household_income_monthly | 198 |
| household_size | 142 |
| birth_date | 88 |
| immigration_status | 69 (Basic Food only) |
| hours_worked_last_12mo | 60 (PFML only) |
| current_benefits | 11 |
| employment | 9 |
| due_date | 7 |
| age, insurance\*, first_pregnancy, risk_factors, zip, county | 0 |

\* Insurance and benefits both record Medicaid, so each looks unimportant alone. Blanking both together changes 25 decisions.

Risk factors, first pregnancy, ZIP and county don't affect any of the five programs. They matter for home visiting (excluded for now) and for ranking and referral. Age matters in reality, but our rules don't use it yet (see edge cases).

**The most common reasons for "missing info"** (personas affected): hours worked 13, immigration status 12, income 10, self-employed PFML opt-in 9, children's ages 8, household size 2. Household size was skippable 3 times, because income was under the line even for the smallest possible household. The engine already uses that shortcut, and the form could too.

## 5. How the known caveats change results

| Caveat | Scenario | Personas changed | Effect |
|---|---|---|---|
| Apple Health 215% (chart) vs 210% (statute) | `ah_210` | 5 | All 5 lose Apple Health, and with it WIC-later and First Steps. The gap is $67 to $186 a month depending on household size. Every persona in that band flips. |
| Basic Food categorical eligibility (fixed in PR #5) | baseline now uses the 200% FPL table | n/a | PR #5 now encodes the DSHS categorical-eligibility table (200% FPL waives the gross, net and resource tests). With the earlier 130% line, **13 personas** got a different answer: 10 lost Basic Food and 3 dropped from needs-review to not eligible. For a pregnant mother in a household of 3, the line is $3,607 a month, not $2,292. |
| Basic Food 130% only applies to non-CE households | `bf_non_ce_130` / `bf_non_ce_130_fy2027` | 13 | Matters only for households that lose categorical eligibility, such as a member disqualified for an intentional program violation or for work rules. The intake doesn't ask, and probably shouldn't. Updating the 130% table to the FY2027 COLA changes no personas. |
| H.R.1 immigrant SNAP rules | `hr1_lawfully_present_ok` / `_out` | 5 | Lawfully present non-citizens' Basic Food result depends entirely on a rule we haven't verified. We show them as **needs review**. |
| Home visiting excluded | n/a | n/a | 31 first-time pregnant personas would be the main candidates. They get no result today. |

Also, 9 personas are already enrolled where our rules alone would say no or unsure (6 WIC, 3 Basic Food). In this synthetic set that is partly by construction, but with real intakes this kind of mismatch is a useful QA signal for the review UI. The engine shows the program as current and keeps the rule's verdict in the note.

## 6. Edge cases the rules don't settle

1. **Household size means different things per program.** Apple Health and WIC count the unborn child, but Basic Food doesn't. Twins add 2. One `household_size` field can't serve all three, so the intake should collect adults, children and expected babies separately and derive each count.
2. **Pregnant minors.** 10 personas are minors. Whose income counts (theirs, a partner's, their parents') depends on tax-dependent rules we haven't encoded. We flag `minor_household_composition_unclear`.
3. **Mixed-status families.** An undocumented parent with a US-citizen baby: the parent can't get Basic Food, but the baby may, using prorated income. We return needs-review.
4. **First Steps after the parent loses Apple Health.** Infant Case Management depends on the infant's Apple Health, which uses child income limits we haven't loaded (5 needs-review results).
5. **WIC postpartum 6–12 months** depends on breastfeeding, which isn't collected. The infant still qualifies, so the result is right but the explanation is incomplete.
6. **PFML qualifying period** is the first four of the last five completed quarters, not "the last 12 months". We approximate it and flag every PFML result. Self-employed opt-in, the 12-month bonding window and federal or tribal exclusions are not verified.
7. **Postpartum window boundaries**: "12 months starting the month after pregnancy ends" versus "first birthday" differ by up to a month. The maternity-cycle definition (WAC 182-533-0315) is still unread.
8. **Pregnancy loss**: the after-pregnancy period follows any pregnancy end, but `pregnancy_status=not_pregnant` loses that.

## Implications

**Product and API**
- Add a fifth status, **needs review**: "the rules don't settle this". It's different from "missing info", which means the client didn't answer. It needs a `docs/api.md` change affecting Lanes B and C.
- Model **eligibility chains** ("after Apple Health enrollment") as a first-class `starts` condition, not just a date.
- Return **borderline** flags near income lines, and the rule-set version and effective dates.
- The 25 personas with nothing still need somewhere to go: Washington Connection screener, 211 link, and adult Apple Health.

**Intake form**
- Order questions by impact: pregnancy status and dates, then income, then household (adults, children with ages, expected babies), then hours worked. Ask immigration status last, mark it optional, and explain that it affects only Basic Food here.
- Add these fields: pregnancy end date (covers loss), breastfeeding, children's ages, self-employed PFML opt-in, infant's coverage, and for minors, whether they live with parents.
- Skip household size when income is under the smallest possible line.

**Data and rules (Lane D / A)**
- Basic Food now uses PR #5's 200% categorical-eligibility table. The 130% table (non-CE households only) should still get the FY2027 update, but it changes no personas.
- Settle 210% vs 215% by citing the HCA chart dollars, and show a borderline flag in that band.
- Read WAC 182-533-0315 and verify the H.R.1 immigrant SNAP rules.

**Demo personas** (all synthetic, from this set)
- **SYN-WA-002**: shows the chain and the cliff. Pregnant with Apple Health now, and WIC and First Steps waiting on enrollment. $100 more a month loses all three.
- **SYN-WA-044**: an undocumented pregnant persona who still qualifies for Apple Health, WIC and First Steps.
- **SYN-WA-059**: postpartum and undocumented, with Apple Health, WIC and PFML now, and First Steps after enrollment.
- **A not-pregnant persona and a postpartum persona past 12 months**: show what the tool can't see yet.
- **SYN-WA-035**: "prefer not to say" on immigration still gets Apple Health, WIC and First Steps now, and PFML later. Only Basic Food is held back.

## Sources used

The thresholds come from PR #5 (`data/reference/wa_income_limits.json`, `data/SOURCES.md`), including the Basic Food categorical-eligibility table (`dshs-eaz-basic-food-ce`, `wac-388-414-0001`). One more source was checked on 2026-12-04 for this experiment. It is official, current and public, and it is used only for a sensitivity scenario:

| ID | Source | Checked |
|---|---|---|
| `usda-snap-cola-fy2027` | USDA FNS, SNAP FY2027 cost-of-living adjustments (https://www.usda.gov/sites/default/files/guidance-documents/fna.snap-cola2027.pdf) | The 130% gross line for 1 person is $1,729, which matches 130% x $15,960 / 12. Effective 2026-10-01. Read through a web fetcher. The container couldn't download the PDF, so Lane A should confirm against the file. |
