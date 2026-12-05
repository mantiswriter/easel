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
python3 evals/benchmark_unite_us/assemble.py
python3 evals/benchmark_unite_us/score.py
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

No new external data source is added by this folder.
