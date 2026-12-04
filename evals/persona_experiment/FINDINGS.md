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
