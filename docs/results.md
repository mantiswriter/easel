# Results

All numbers come from synthetic data. Source files are linked; quote from them, not from this page, if they differ.

## 1. Benchmark: our top 3 vs. Unite Us (26 synthetic clinic visits)

**Latest is v7 (after PR 23, 2026-12-05).** Later resource rounds and the data audit (rounds 24 to 33, ending at
3,746 checked rows) merged after it and have not been re-scored yet (a v8 would; use the
`rescore-unite-us-benchmark` skill).

Full write-up: [`evals/benchmark_unite_us/README.md`](../evals/benchmark_unite_us/README.md).

**Why Unite Us:** Isaac picked it because the team knows it from Kaiser (Kaiser's public resource directory runs
on Unite Us). findhelp was considered (used inside Epic, KLAS #1) but **not run** ("not for now").

**Method:** 26 synthetic recorded visits (`cases_src.py`) across WA, 10 languages, ages 19–41, rural and urban,
access limits (no car, no phone, Deaf/ASL, unsheltered). Claude extracted the survey v3 intake with verbatim quotes;
our recommender gave a top 3; Unite Us was searched by hand on Kaiser's public directory for each asked need
(as-is = rank 1; navigator-picked = a navigator skimming the top 8). Need match and eligibility were judged per item
(`judgments.py`), the rest computed (`score.py`). Core fit = need + eligibility + access + language + contact,
0–2 each, /10.

### History (each version re-ran our side only; Unite Us lists and rubric unchanged)

| Version | What changed | Core fit /10 | Asked needs covered | Cases fully covered | Direct need match | Can't use | W/T/L vs nav-picked |
|---|---|---|---|---|---|---|---|
| v1 (PR 12) | baseline | 7.42 | 65% | 9 | 51% | 5% | 11/3/12 |
| v2 | gap fill: LIHEAP, DSHS CSOs, paid leave and Lifeline lines | 7.74 | 75% | 12 | 60% | 4% | 17/0/9 |
| v3 (PR 15) | rank uncovered needs first; site limits read | 7.87 | 81% | 15 | 63% | 3% | 15/1/10 |
| v4 (PR 18) | direct help above hotlines; food banks outside Seattle | 8.13 | 86% | 17 | 71% | 3% | 16/2/8 |
| v5 (PR 20) | +303 records (First Steps, home visiting, diaper banks...) and guards | 8.18 | 95% | 23 | 76% | 1% | 16/3/7 |
| v6 (PR 21) | DV/SA programs all counties, rural clinics | 8.18 | 97% | 24 | 76% | 1% | 16/3/7 |
| **v7 (PR 23)** | rent ≠ housing for unsheltered; service areas; LGBTQIA+ gate | **8.22** | **98%** | **25** | **77%** | **1%** | **16/4/6** |
| Unite Us as-is | | 6.40 | 52% | 6 | 42% | 41% | |
| Unite Us navigator-picked | | 6.87 | 83% | 16 | **88%** | 3% | |

**Where we win:** eligibility filtering (Unite Us ranks by distance; 41% of its first results are things the person
can't use: senior, veteran, K–6, psychiatric-discharge housing...), saying why with cited sources, rural and
non-English cases where Unite Us returns far-away or empty results.

**Where Unite Us still wins:** direct need match (88% vs 77%) and contact details (1.45 vs 1.26 /2; most of our
records have no hours because the official datasets publish none).

**Only uncovered need in v7:** AMB-06, time off work for a self-employed parent not opted in to paid leave; the
engine correctly says she doesn't qualify.

### Caveats (say these whenever the numbers are shown)
- **One rater, not blind.** Claude ran the searches and judged both tools. A **human blind re-score** with the
  label-shuffled `scoring_sheet.md` (key in `scoring_key.json`) is pending.
- Cases were written by the same team that built the tool; they may favour needs our data covers.
- Two rubric dimensions ("says whether this person qualifies", "source cited") favour our design, so the headline
  is core fit without them.
- Unite Us was searched on the public Kaiser directory, not the staff referral platform.
- Our distance is from the ZIP centroid.

## 2. Persona experiments (100 synthetic personas per run)

Full write-up: [`evals/persona_experiment/FINDINGS.md`](../evals/persona_experiment/FINDINGS.md).

- **Run 1** (5 programs): "later" matters as much as "now"; income lines are cliffs ($100 more/month changed results
  for 9 of 90); Basic Food's line is 200% FPL for categorically eligible households, not 130% (fixed).
- **Run 2** (14 programs, intake v2): added programs mostly deepen help for people already covered (+3.5 programs
  each); baby's Apple Health (to 317% FPL) is the best gap closer; "pregnancy ended" recovers people run 1 missed;
  skip logic halves the form (10.6 of 22 questions).
- **Run 3** (18 programs, needs-first survey v3): interview-profile families (30–42, several kids, one income) can act
  on 8.7 programs vs 5.5; **doubled-up housing** makes all 16 such personas Early Head Start likely fits; child care
  is the most-asked need and hardest to meet (14 who asked get no child-care program); the Hunger Vital Sign found
  52 with food need vs 18 who asked; needs change the order, never the answer (0 status changes, 76 top-3 changes);
  15.3 of 27 questions on average, about grade 3 reading level.

## 3. Site recommendations and edge cases

- Run 3 personas ([`evals/site_recs/README.md`](../evals/site_recs/README.md)): 98 of 100 get 3 sites; asked needs met
  directly 87%, met at all 94%; 130 exclusions, each with rule ids.
- **306 edge-case profiles** ([`evals/site_recs/edge_cases/RESULTS.md`](../evals/site_recs/edge_cases/RESULTS.md)), at
  least one in each of the 39 counties; EDGE-51 to 100 (PR 25) spread closer to real users (King-heavy, 16
  languages, many immigration and housing situations), and later profiles cover the optional questions and each resource round:
  **306 pass, 0 fail, 12 known gaps, 17 warnings** (re-run 2026-12-06 on main after PR 84). Most known gaps are languages no checked source lists staff for (e.g. Marshallese,
  Mam, Mixteco).

## 4. Tests (2026-12-06, main after PR 84)
- `data/services/tests`: 90 tests OK. `web/demo/tests`: 23 tests OK (all 27 samples end to end).
- `evals/transcript_tests/tests`, `data/services/places/tests`, `data/services/ratings/tests`: OK.
