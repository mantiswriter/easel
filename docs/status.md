# Status, open questions and next steps

As of **2026-12-06 ~21:30 UTC**, `main` after PR 84 (data audit round 33). Update this page when something here
changes.

## Where things stand

- **Built and working end to end:** needs-first intake (survey v3), the deterministic engine for 19 programs, the
  services database (3,746 rows in all 39 counties, 79 resource types), the top-3 recommender, the follow-up plan and
  the demo app. See [`architecture.md`](architecture.md).
- **Data:** 33 rounds of data work; rounds 24 to 33 audited rows against each organization's own site
  ([`data/services/AUDIT_SUMMARY.md`](../data/services/AUDIT_SUMMARY.md)).
- **Tests on `main` (2026-12-06):** 90 services tests, 23 demo tests, transcript, places and ratings tests all pass;
  306 of 306 edge-case profiles pass (12 known data gaps, 17 warnings).
- **Benchmark:** latest is v7 (2026-12-05), scored before the data audit and later resource rounds. Not re-scored
  since; a v8 would use the `rescore-unite-us-benchmark` skill.

## Open PRs and unmerged work

| What | Where | State |
|---|---|---|
| Submission write-up (`docs/submission/`) and a summary of Claude's work (`docs/claude-work-summary.md`) | PR 85 | Open. The root README links both, so merge it first or together |
| Duplicate Google place matches removed (`data/services/places/out/place_matches.csv`, Meagan's review) | PR 75 | Open since 2026-12-06 02:00 UTC, waiting on the team |
| **Easel**, Venkat's rework of the demo: new design, top 3 drive the next steps, live Google reviews, OpenAI as a second live-extraction option, 25 eval cases with a DeepEval harness, Codespaces, Render and Vercel deploy configs. Live at easel-wa.vercel.app | branch `web/openai-extraction` (no PR) | Up to date with `main`; its 39 demo tests and the 306 edge cases pass. Team to decide on merging (see below) |

Other remote branches are almost all merged `claude/*` work branches; see "Decisions" below.

## Decisions waiting on the team

1. **Human blind re-score of the benchmark.** Claude ran and judged both tools. A person should score
   `evals/benchmark_unite_us/scoring_sheet.md` (labels shuffled; key in `scoring_key.json`) before the numbers go
   outside the team.
2. **Easel branch:** merge into `main` or keep separate. Before a merge: its eval cases live in `web/demo/evals/`
   rather than `evals/`; `render.yaml` deploys from the branch, not `main`; it adds OpenAI as a live-extraction
   option next to Claude.
3. **Unite Us listings in the repo.** `evals/benchmark_unite_us/` stores the 80 Unite Us picks scored in the
   benchmark. Unite Us's terms forbid collecting its listings without written consent, which is why no further
   comparison was run. The repo is private; decide what stays if it is shared more widely.
4. **Old branches:** delete the merged `claude/*` branches or keep them.
5. **Crisis pregnancy centers**: include faith-based pregnancy aid centers (and groups meeting at them) or not.
   Currently left out (`DECISIONS.md`, 2026-12-05).
6. **Organizations registered under a private person's name** (about 6 NPPES NPI-2 rows, such as a solo midwife's
   practice): keep or filter for privacy.
7. **NPPES individual providers** (`NPPES_INCLUDE_INDIVIDUALS=1`): off; needs a decision before committing.
8. **findhelp** as a second benchmark: not run (Isaac: "not for now").
9. **PRAPARE exact wording**: would need NACHC notified first.
10. **Who owns the billed Google Places key** used for live ratings and place matching.

## Known gaps

- The day-1 lanes A (LLM rule extraction), B (`POST /eligibility` service) and C (production UI with click-to-source
  and a rule review screen) were not built as planned; Lane D's prototype is the working system. `extraction/`,
  `engine/` and `api/` hold only READMEs.
- Rules cite source ids, not verbatim `source_quote`s yet.
- `docs/api.md` is a stub and doesn't describe survey v3 statuses (`likely_fit`, `declined`), top 3 or follow-ups.
- Live Claude extraction in the demo (`web/demo/live_check.py`) has not been recorded as tested on `main`; the demo
  runs on saved extractions by default.
- Hours missing for most records (WIC, Head Start, NPPES and coordinated entry lists publish none).
- Thin fit data: only 180 of 3,746 sites state a language of care; LGBTQ+-affirming tags only where an org states
  them. 12 of the 306 edge-case profiles hit known gaps, mostly staff languages no checked source lists (Marshallese,
  Mam, Mixteco).
- Private child care centers are not listed by design (2026-12-05); families are pointed to the Child Care Aware
  referral line.
- Engine open items: Early Head Start homeless rule for **expectant** families unverified; WCCC rules for students;
  how to book NEMT rides not sourced; immigrant eligibility after the 2025 federal law change marked *needs review*.
- Translations: question ids are stable, but no translations (needs a qualified translator).
- Planned Parenthood's center list blocked the builder; PP rows come from hand-checked curated rows instead. The
  Nurse-Family Partnership site list is not public.
- WIC clinic GIS layer is about 2 years old (flagged stale).

## Suggested next steps

- Human blind re-score, then re-score as v8 on the audited database (`rescore-unite-us-benchmark` skill).
- Port `engine_v3.py` into `/engine` behind `POST /eligibility` and update `docs/api.md` (shared contract PR).
- Extraction of the programs' documents into `schema/rule.schema.json` with verbatim quotes, checked against
  `engine_v3.py`.
- Fill hours and languages from organizations' own pages.
- Anyone with an API key: run `web/demo/live_check.py` and record the result.
