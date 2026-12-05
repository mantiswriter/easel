# Benchmark: our top 3 vs Unite Us top 3 (26 synthetic ambient-listening cases)

**All cases are SYNTHETIC.** No real patients or real conversations were used.

## Question

Given what comes out of a recorded clinician–patient visit, how well do our top-3 recommendations fit the person,
compared with what a navigator would get from Unite Us (Kaiser's resource directory)?

## Result (26 cases, 3 slots each)

Core fit is need + eligibility + access + language + contact details, 0–2 each, max 10. "Per slot" counts an empty
slot as 0. Unite Us is scored twice: **as-is** (rank 1 of each need's search) and **navigator-picked** (a navigator
skims the top 8 and skips obvious misfits). The navigator-picked list is the fairer comparison for real use.

| Metric | Ours | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|
| Core fit per slot (/10) | **7.42** | 6.40 | 6.87 |
| Core fit per filled item (/10) | 7.42 | 6.40 | **8.00** |
| Empty slots (of 78) | 0 | 0 | 11 |
| Items the person very likely qualifies for | **69%** | 35% | 64% |
| Items the person clearly does not qualify for | 5% | 41% | **3%** |
| Items that directly match an asked need | 51% | 42% | **88%** |
| Asked needs covered by the top 3 | 65% | 52% | **83%** |
| Cases with every asked need covered | 9 | 6 | **16** |
| Access (distance vs travel limit, /2) | **1.91** | 1.82 | 1.84 |
| Language match (/2) | **1.54** | 1.23 | 1.22 |
| Contact details shown (/2) | 0.99 | 1.37 | **1.45** |
| Says whether this person qualifies (/2) | **1.62** | 0.86 | 0.82 |
| Source cited (/2) | **2.00** | 1.00 | 1.00 |
| Total, all 7 dimensions (/14, per item) | **11.04** | 8.26 | 9.82 |

Case by case on core fit per slot (a difference under 0.3 counts as a tie):
ours beats Unite Us as-is in **18** cases, ties 2, loses 6. Against navigator-picked Unite Us it is even:
ours wins **11**, ties 3, loses **12**.

Overlap is small: no listing appears in both tools' top 3 for any case, and the same organization appears in both
in only 5 cases (Family Health Centers, Yakama Nation, Perinatal Support WA, Moses Lake CHC, HealthPoint). The two
tools mostly surface different things for the same person.

### Where we win

- **Eligibility filtering.** Unite Us ranks by distance only, so its first result is often a program the person
  cannot use: senior and veteran programs, Medicare help, K–6 classes, supportive housing for people leaving
  psychiatric hospitals, low-income child care for a high-income family (AMB-13). 41% of its as-is items fail
  the person; 5% of ours do.
- **Saying why.** Each of our items says whether this person qualifies now or later, from program rules with
  cited source text. Unite Us shows the program's general criteria, not a check against the person.
- **Rural and language cases.** Unite Us often has nothing near Colville, Toppenish, Moses Lake or Pasco (results
  came from Spokane, Oregon or further), and its navigator-picked list ran out in 11 slots. We fill every slot.

### Neither tool handles language well

Our language score (1.54) is higher than Unite Us (1.22), but that is mostly a rubric artifact: our records rarely
list languages, which scores 1 ("unknown"), while Unite Us cards list languages that leave out the person's, which
scores 0. In the Marshallese, Dari, Tagalog, Mandarin and Vietnamese cases, neither tool showed a single service
that listed the person's language.

### Where Unite Us wins

- **Matching the actual need.** With a navigator skimming the list, 88% of Unite Us items hit an asked need against
  our 51%. We leave out needs our data doesn't cover (paid leave, phone/internet, utilities) and fill slots with
  generic or unasked items (the Help Me Grow hotline appears in 15 of 26 cases; DCYF child care centres fill slots
  for families who didn't ask for child care).
- **Contact details.** Unite Us usually shows phone and hours. Most of our records have no hours.
- **Specific programs.** Perinatal Support WA warm line, CYSHCN and ESIT, Yakama WIC, MSS insurance help,
  eviction and rent programs, grief groups.

### Bugs in our tool this found (to fix in data/services and the recommender)

1. AMB-16: Toppenish CDC (Migrant & Seasonal Early Head Start) is recommended to a family the program rules don't
   screen as eligible, because the site also has an `early_head_start` tag.
2. Global Solidarity Network has no map point and is placed at the King County centre (shown as 2.5–6.4 km; it is
   about 20 km away in Shoreline).
3. Dental clinic sites (FHC Omak Dental, NEW Health Colville Dental, Peninsula Kitsap Way Dental) match
   "health coverage" because the whole health centre is tagged.
4. STOP Kent and Swedish Ballard Addiction Recovery are tagged as pregnancy support.
5. Doula Tab LLC has an out-of-state (619) phone number.
6. No coverage at all for `time_off_work` (PFML), `phone_internet` or `utilities`.

Unite Us problems seen: "Out-of-Network Organization" placeholder cards (AMB-11), a home health agency ranked first
for ride coordination, no service type for paid family leave, and no local eviction-prevention results in the
Tri-Cities.

## Re-run after filling the gaps (2026-12-05)

Isaac asked to fill the gaps this benchmark found: needs with no services, and missing phone numbers and hours.
What was added to `data/services` (each source checked on the official page; see `data/services/SOURCES.md`):

- **Utility bills:** the LIHEAP energy assistance agency for every one of WA's 39 counties (30 offices), from
  Commerce's current county list, with phone, hours and rules read on each agency's own page.
- **Emergency cash and Basic Food:** 51 DSHS Community Services Offices with address, coordinates and hours.
- **Paid leave:** the Paid Family and Medical Leave customer care line (phone, hours).
- **Phone and internet:** the Lifeline Support Center (phone, hours, English and Spanish).
- **Recommender fixes:** those sites count only for the need they really serve, and a benefits office is not
  offered for a program the person already receives.

Unite Us lists, judgments of old items and the rubric are unchanged. `rerun_ours.py` makes two new top-3 files:
`pr11` is the current data and recommender (it includes another thread's PR 11 changes) without the three new
sources, so the difference between `pr11` and `v2` is the gap-fill alone. 26 new items were judged the same way
(they are at the end of `judgments.py`).

| Ours | v1 (above) | pr11 | v2 (gap-fill) | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|---|---|
| Core fit per slot (/10) | 7.42 | 7.51 | **7.74** | 6.40 | 6.87 |
| Asked needs covered | 65% | 67% | **75%** | 52% | 83% |
| Cases with every asked need covered | 9 | 9 | **12** | 6 | 16 |
| Items that directly match an asked need | 51% | 55% | **60%** | 42% | 88% |
| Items the person clearly can't use | 5% | 4% | 4% | 41% | 3% |
| Contact details shown (/2) | 0.99 | 1.01 | **1.15** | 1.37 | 1.45 |
| Case wins / ties / losses vs navigator-picked | 11 / 3 / 12 | 14 / 3 / 9 | **17 / 0 / 9** | | |
| Case wins / ties / losses vs Unite Us as-is | 18 / 2 / 6 | 20 / 4 / 2 | **22 / 2 / 2** | | |

`pr11` and `v2` include PR 11's latest fixes (substance use programs only for people with substance use; sites
without coordinates placed at their city's centre), which came from the two problems this re-run flagged.

What changed: utility-bill cases now get their county's energy assistance agency (AMB-04 Omak, AMB-21 Kennewick
with a shut-off notice), and phone/internet cases get Lifeline (AMB-07, AMB-22, AMB-24). AMB-05 now gets the paid
leave line. AMB-06 (self-employed, not opted in) correctly still gets no paid leave site: the engine rules say
she is not eligible.

What did not change, honestly:

- **Hours are still missing for most of our records.** The official datasets for WIC clinics, child care, Head
  Start, ride brokers, coordinated entry and NPPES publish no hours, and the Help Me Grow and Perinatal Support
  pages don't list them. We did not guess. The new sources all carry hours where the agency states them.
- DCYF's child care dataset has a phone column, but only for 252 of 2,543 licenses and tied to a named contact
  person, so we did not use it (privacy). Child care rows still show no phone.
- Unite Us with a navigator still matches the asked need far more often (88% vs 60%). Our remaining misses
  are mostly generic fills (the Help Me Grow hotline in many cases) and unasked needs filling the third slot.

## v3: after PR 15 (2026-12-05)

PR 15 (other data thread) changed the recommender: picks now aim at the needs not yet covered, and a site's own
stated limits (age bands, non-parenting only, HEN-only) are read from its name or notes. Commit f631438 fixed the
one regression the first v3 run found: the young-adult coordinated entry row (non-parenting, 17.5 to 24) was being
picked for AMB-01 and AMB-25. They now get the King County Emergency Family Shelter Intake line instead, which
serves families with children and people who are pregnant. Same Unite Us lists, rubric and judging; the new items
are judged at the end of `judgments.py`. Files: `ours_top3_v3.json`, `items_v3.json`, `scores_v3.csv`,
`results_v3.json` (`python3 rerun_ours.py ours_top3_v3.json`, then `assemble.py` and `score.py` with
`ours_top3_v3.json _v3`).

| Ours | v2 (gap-fill) | v3 (PR 15 + f631438) | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|---|
| Core fit per slot (/10) | 7.74 | **7.87** | 6.40 | 6.87 |
| Asked needs covered | 75% | **81%** | 52% | 83% |
| Cases with every asked need covered | 12 | **15** | 6 | 16 |
| Items that directly match an asked need | 60% | **63%** | 42% | 88% |
| Items the person clearly can't use | 4% | **3%** | 41% | 3% |
| Location fit (/2) | 1.50 | **1.56** | 1.23 | 1.22 |
| Contact details shown (/2) | 1.15 | 1.17 | 1.37 | 1.45 |
| Case wins / ties / losses vs navigator-picked | 17 / 0 / 9 | 15 / 1 / 10 | | |
| Case wins / ties / losses vs Unite Us as-is | 22 / 2 / 2 | **24 / 1 / 1** | | |

Coverage is now almost level with a navigator using Unite Us (81% vs 83% of asked needs, 15 vs 16 cases fully
covered), and every average is up. Wins against the navigator-picked lists fell from 17 to 15 even so, because two
close cases flipped: AMB-07 (the generic Help Me Grow hotline replaced a school-based clinic, 7.00 to 6.33 vs 6.67)
and AMB-09 (a second midwifery practice replaced the hotline, 9.00 to 8.67, now a tie). Both are within one point
per slot. The main remaining gap is still direct need match (63% vs 88%), and the Help Me Grow hotline as a
generic third pick is the largest single cause.

## v4: after PR 18 (2026-12-05)

PR 18 (other data thread, head 9142266) ranks sites that give help directly above hotlines that only help people
apply, adds 24 food banks outside Seattle, skips school-based health centres, and counts a mutual-aid group's
rent help as indirect. Same Unite Us lists, rubric and judging; 14 new items are judged at the end of
`judgments.py`. Files: `ours_top3_v4.json`, `items_v4.json`, `scores_v4.csv`, `results_v4.json`.

| Ours | v3 | v4 (PR 18) | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|---|
| Core fit per slot (/10) | 7.87 | **8.13** | 6.40 | 6.87 |
| Asked needs covered | 81% | **86%** | 52% | 83% |
| Cases with every asked need covered | 15 | **17** | 6 | 16 |
| Items that directly match an asked need | 63% | **71%** | 42% | 88% |
| Items the person clearly can't use | 3% | 3% | 41% | 3% |
| Location fit (/2) | 1.56 | 1.60 | 1.23 | 1.22 |
| Contact details shown (/2) | 1.17 | 1.27 | 1.37 | 1.45 |
| Case wins / ties / losses vs navigator-picked | 15 / 1 / 10 | **16 / 2 / 8** | | |
| Case wins / ties / losses vs Unite Us as-is | 24 / 1 / 1 | 23 / 1 / 2 | | |

Help Me Grow is no longer in any of our top 3 lists (it was in 13 of 26 in v3). We now cover more of the asked
needs than a navigator using Unite Us (86% vs 83%; 17 vs 16 cases fully covered) and beat it on fit in 16 cases.
Direct need match rose 8 points (63% to 71%) but is still below the navigator's 88%: some slots go to a second
site for a need already covered, or to an unasked need (Lifeline, not asked for, fills slot 3 in AMB-03 and AMB-11).

Still open:

- **Pregnancy and parenting support** is the need we miss most (AMB-05, 16, 17, 18).
- **AMB-25** (pregnant, unsheltered, Seattle) now gets the family shelter intake line, but its food slot is a
  mutual-aid group 23.5 km away; the nearby WIC clinic it had in v3 dropped out.
- An earlier PR 18 head had two wrong picks (a mutual-aid group as housing for AMB-25, a middle school clinic for
  an infant in AMB-11); both are fixed at 9142266.

## v5: after PR 20 (2026-12-05)

PR 20 (other data thread, head 16a95a1, includes PR 18) adds 303 records led by pregnancy and parenting support
(First Steps MSS/ICM providers, DCYF home visiting, community action agencies, county food lead agencies, diaper
banks, perinatal mental health, legal aid, transit fare help) and changes the recommender: Migrant & Seasonal Head
Start is never recommended, First Steps/NFP only when eligible, out-of-area remote services dropped, the same place
from two sources shown once, a second site for a met need never beats a first site for another asked need, and
"to the child's Nth birthday" and disability-only limits honored, WIC no longer
counts as meeting baby supplies directly, private practices rank below community programs for pregnancy and
parenting support until a community option is picked, homelessness-only rows go only to people who are homeless or
at risk, and First Steps sites are skipped for people with private or other insurance. 22 new items are judged at the end of `judgments.py`, using each
record's own eligibility notes. Files: `*_v5.*`.

| Ours | v4 (PR 18) | v5 (PR 20) | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|---|
| Core fit per slot (/10) | 8.13 | **8.18** | 6.40 | 6.87 |
| Asked needs covered | 86% | **95%** | 52% | 83% |
| Cases with every asked need covered | 17 | **23** | 6 | 16 |
| Items that directly match an asked need | 71% | **76%** | 42% | 88% |
| Items the person clearly can't use | 3% | **1%** | 41% | 3% |
| Location fit (/2) | 1.60 | 1.60 | 1.23 | 1.22 |
| Contact details shown (/2) | 1.27 | 1.26 | 1.37 | 1.45 |
| Case wins / ties / losses vs navigator-picked | 16 / 2 / 8 | 16 / 3 / 7 | | |
| Case wins / ties / losses vs Unite Us as-is | 23 / 1 / 2 | 22 / 2 / 2 | | |

Gains: AMB-09, AMB-16 and AMB-18 now get a real parenting-support pick (Brigid Collins, Parent Trust's help line,
FamilyWorks), and AMB-20 gets a nurse-led postpartum group. An earlier PR 20 head had three wrong picks (food
banks counted as health coverage, a clinic listed twice, PREPARES and then a disability parent group after a
pregnancy loss); all are fixed, and AMB-14 has the Perinatal Support warm line again.

Coverage is now well ahead of a navigator using Unite Us (95% vs 83% of asked needs; 23 vs 16 cases fully
covered), with fit per slot and items the person can't use at least as good as v4. Earlier PR 20 heads had wrong
picks that matched a need by type while the person couldn't use them (homelessness-only diaper delivery for a housed
family, First Steps for a privately insured parent); both are fixed. Still open:

- **AMB-07** (housed, Everett) has no usable baby supplies pick (the WIC clinic gives formula, not diapers).
- **AMB-05, AMB-17, AMB-18** get DCYF home visiting (Open Arms) whose eligibility the source doesn't state.
- AMB-06 still misses time off work (self-employed, not opted in to paid leave), and AMB-25's food slot is a
  mutual-aid group 23.5 km away.

Direct need match (76% vs 88%) is the one figure where a navigator using Unite Us is still clearly ahead.

## v6: after PR 21 (2026-12-05)

PR 21 (other data thread, head 355c1ad) fills county gaps: DSHS domestic violence and sexual assault programs in
all 39 counties, diaper banks, perinatal support groups, community action agency rent and shelter help, CMS rural
health clinics and Whitman County food. New recommender guards: no fathers' groups for pregnant women, a group held
in another language needs that language, and community-specific DV programs are left for a navigator. Files: `*_v6.*`.

Judging change: Babies of Homelessness was judged "not usable" for AMB-07 (housed) in v5 from its homepage
wording ("families ... facing homelessness"). Its Need Diapers page lists only King/Snohomish residence, household
income at or below 30% of area median income and a child in diapers, with no housing criterion (checked on the page
2026-12-05). It is now judged usable for AMB-07; the v5 files keep the score made at the time.

| Ours | v5 (PR 20) | v6 (PR 21) | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|---|
| Core fit per slot (/10) | 8.18 | 8.18 | 6.40 | 6.87 |
| Asked needs covered | 95% | **97%** | 52% | 83% |
| Cases with every asked need covered | 23 | **24** | 6 | 16 |
| Items that directly match an asked need | 76% | 76% | 42% | 88% |
| Items the person clearly can't use | 1% | 1% | 41% | 3% |
| Contact details shown (/2) | 1.26 | 1.24 | 1.37 | 1.45 |
| Case wins / ties / losses vs navigator-picked | 16 / 3 / 7 | 16 / 3 / 7 | | |
| Case wins / ties / losses vs Unite Us as-is | 22 / 2 / 2 | 22 / 2 / 2 | | |

Only three cases changed. AMB-07 now gets a usable diaper source, so every asked need is covered. AMB-13 gets a
Clark County perinatal peer group instead of the statewide warm line (neither was asked for). AMB-21's top 3 now
leads with one general community action agency row ("call to ask what is offered") in place of the specific LIHEAP
office and county housing office, and its second slot is a health centre she didn't ask about: same score, but a
less specific list.

Still open: AMB-06 (self-employed, no paid leave) and AMB-25 (food slot is a mutual-aid group 23.5 km away). Direct
need match (76% vs 88%) is still the one figure where a navigator using Unite Us is ahead.

## v7: after PR 23 (2026-12-05)

PR 23 (other data thread, head 436e617): rent help no longer counts as housing for people in shelter or with no
steady place, sites are not offered outside their stated service area, dental-only health centre sites no longer
count as child health, CYSHCN coordinators and fare-free transit in 9 counties are added, and rows for LGBTQIA+
people are offered only when the person asks for LGBTQ-affirming services. Files: `*_v7.*`.

An earlier PR 23 head (72f0ed2) offered an online group for LGBTQIA+ parents as the emotional support pick in five
cases where nothing says the person is LGBTQIA+ (judged not usable; at that head core fit fell to 8.00 and asked
needs covered to 92%). The gate at 436e617 fixed it, and those five cases are back to their v6 picks.

| Ours | v6 (PR 21) | v7 (PR 23) | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|---|
| Core fit per slot (/10) | 8.18 | **8.22** | 6.40 | 6.87 |
| Asked needs covered | 97% | **98%** | 52% | 83% |
| Cases with every asked need covered | 24 | **25** | 6 | 16 |
| Items that directly match an asked need | 76% | **77%** | 42% | 88% |
| Items the person clearly can't use | 1% | 1% | 41% | 3% |
| Contact details shown (/2) | 1.24 | 1.26 | 1.37 | 1.45 |
| Case wins / ties / losses vs navigator-picked | 16 / 3 / 7 | **16 / 4 / 6** | | |
| Case wins / ties / losses vs Unite Us as-is | 22 / 2 / 2 | **23 / 2 / 1** | | |

Only AMB-25 changed: the pregnant, unsheltered client now gets a nearby health centre, a WIC clinic and the family
shelter intake line instead of a mutual-aid group 23.5 km away, and ties the navigator. The one need still uncovered
is AMB-06's time off work (self-employed and not opted in to paid leave, so the engine says she doesn't qualify).
Direct need match (77% vs 88%) is still the one figure where a navigator using Unite Us is ahead.

## Caveats (read before quoting the numbers)

- **One rater, not blind.** Need match and eligibility were judged by Claude, the same session that ran the
  searches. A label-shuffled sheet was used, but the rater knew the tools. A human second rating of
  `scoring_sheet.md` is needed before these numbers go in front of anyone outside the team.
- **Synthetic cases written by the same team.** The transcripts were written to test our survey fields; they may
  favour needs our data covers.
- **Two rubric dimensions favour our design** ("says whether this person qualifies" and "source cited"). That is why
  the headline is core fit without them.
- **Unite Us was searched through the public Kaiser directory**, not the referral platform navigators use inside
  Kaiser, which may rank differently and show network status.
- Distance for Unite Us is what the card showed (miles converted to km). Ours is from the ZIP centroid.

## Method

1. `cases_src.py`: 26 synthetic visit transcripts (clinician, patient, interpreter or support person), spread across
   WA (Seattle to Colville to Aberdeen), 10 languages, ages 19–41, several with 4–6 children and chronic
   conditions, and different access limits (phone only, no cell service, Deaf/ASL, unsheltered).
2. `build_cases.py`: extracts the survey v3 intake for each case. Every field carries a verbatim quote from the
   transcript (checked as an exact substring) or is marked as from the chart / not discussed, plus a
   `confirm_with_clinician` flag. Writes `transcripts/`, `extractions.json`, `cases_intake.csv`, then runs the
   PR 10 recommender (`data/services/recommend.py`) and saves our top 3 in `ours_top3.json`.
   26 cases, 497 fields, 342 with a verbatim quote, 263 flagged for confirmation.
3. Unite Us search, by hand in a browser, as a navigator would. The protocol and the service type used for each
   need are in `search_plan.json`. What was visible on each top card is in `uniteus_picks.jsonl`.
4. `assemble.py`: builds `items.json`, the three lists per case.
5. `judgments.py`: need match (N) and eligibility (E) for every item, with notes.
6. `score.py`: computes the rest of the rubric (definitions in its docstring), writes `scores.csv`,
   `results.json`, and the label-shuffled `scoring_sheet.md` with its key in `scoring_key.json`.

### How to run

```
python3 evals/benchmark_unite_us/build_cases.py   # needs data/services/out/services.json (PR 10)
python3 evals/benchmark_unite_us/assemble.py   # baseline; reads services.json for languages, so re-running on newer data changes items.json slightly
python3 evals/benchmark_unite_us/score.py
# re-run after the gap-fill (needs data/services/out/services.json from this branch)
python3 evals/benchmark_unite_us/rerun_ours.py
python3 evals/benchmark_unite_us/assemble.py ours_top3_pr11.json _pr11 && python3 evals/benchmark_unite_us/score.py ours_top3_pr11.json _pr11
python3 evals/benchmark_unite_us/assemble.py ours_top3_v2.json _v2 && python3 evals/benchmark_unite_us/score.py ours_top3_v2.json _v2
```

The Unite Us step is manual and is not re-run by these scripts.

## Unite Us data use

Used for this evaluation only. We recorded the top 3 card names per case and only the card fields needed to score
them (distance, whether phone and hours were shown, listed services, languages, the first words of the eligibility
text, and an 8-character listing id prefix). Nothing from Unite Us is imported into `data/` or used by the
recommender. Searches were run 2026-12-04 and 2026-12-05 (UTC) on the public directory with no login.

findhelp was not run (Isaac: not for now).

## Sources

| Source | Used for | Check |
|---|---|---|
| Kaiser Permanente resource directory on Unite Us, https://kpd.resources.uniteus.io/ | Unite Us top 3 per case | Public, no login; official Kaiser directory; read only, top-3 visible fields kept for evaluation, not redistributed as data |
| `data/services/out/services.json` (PR 10) | Our recommendations | Built from the public sources listed in `data/services/` (WA DOH WIC GIS, HRSA health centre sites, DCYF licensed child care, Head Start locator, NPPES, FindTreatment.gov, HCA transport brokers, King County coordinated entry, hand-checked Help Me Grow, Perinatal Support WA, GSN pages); each record keeps its `source_url` |
| Program rules (engine v3, PR 6) | Eligibility labels on our items | Each rule cites source text, checked in PR 6 |

| WA Commerce LIHEAP county list, https://www.commerce.wa.gov/community-opportunities/liheap/ (updated 2026-11-18), and each agency's energy page | Gap-fill: utility bills | Official, current; facts only; 3 weatherization-only rows dropped; checked 2026-12-05 |
| DSHS office locator, https://www.dshs.wa.gov/office-locations | Gap-fill: emergency cash, Basic Food | Official, current; facts only; tribal-hosted outstations left out; checked 2026-12-05 |
| paidleave.wa.gov/get-help; lifelinesupport.org/get-help; fcc.gov/lifeline-consumer | Gap-fill: paid leave, phone/internet | Official, current; facts only; checked 2026-12-05 |

The gap-fill sources live in `data/services/` (manual/, sources/, SOURCES.md); this folder adds none of its own.
