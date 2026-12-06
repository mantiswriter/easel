# Status, open questions and next steps

As of **2026-12-05 ~07:00 UTC**, main at PR 25. Update this page when something here changes.

## Open PRs and work in progress

| What | Where | State |
|---|---|---|
| Google place IDs and live ratings (`data/services/places/`, `web/demo/google_places.py`) | PR 59 | Matched 2026-12-05 on Meagan's key for every site within 10 miles of the focus ZIPs (797 sites after round 22): 606 counted (317 auto by name + address, 289 confirmed by hand), 66 rejected, 49 not on Google, 4 left for review, 72 added in rounds 18 to 22 not looked up yet. By ZIP: 98118 345 of 468, 98003 245 of 301, 98948 33 of 47. Matching is closed for the hackathon; unmatched sites simply show no Google panel (ranking is unchanged). To finish later: `match --radius-mi 10`, then `review --by <initials> --radius-mi 10`. Run `prune` after any rebuild that removes sites |
| Verified WA program source manifest (`data/SOURCES.md`, `VERIFICATION.md`, `fetch_sources.sh`, income limits JSON) | PR 5 | Merged. The engine's source ids point at it |
| Live Claude extraction check (`web/demo/live_check.py`) | PR 17 | Merged. Live mode is **untested**: needs an Anthropic API key (`ant auth login` or `ANTHROPIC_API_KEY`) |
| Resources round 4 (KCSC food bank and parenting, ECS social services, WSHRC pregnancy job complaints; EDGE-51 to 100) | PR 25 | **Merged** after benchmark v7; benchmark not yet re-scored (v8). Further resource rounds may run on `claude/resources-round*` branches: check before editing `data/services/` |

## Decisions waiting on the team

1. **Human blind re-score of the benchmark.** Claude ran and judged both tools. A person should score
   `evals/benchmark_unite_us/scoring_sheet.md` (labels shuffled; key in `scoring_key.json`) before the numbers go
   outside the team.
2. **Crisis pregnancy centers**: include faith-based pregnancy aid centers (and groups meeting at them) or not.
   Currently left out; leads are in `data/services/SOURCES.md`.
3. **Organizations registered under a private person's name** (about 6 NPPES NPI-2 rows such as a solo midwife's
   practice): keep or filter for privacy.
4. **Including NPPES individual providers** (`NPPES_INCLUDE_INDIVIDUALS=1`): off; needs a decision before committing.
5. **findhelp** as a second benchmark: not run (Isaac: "not for now").
6. **PRAPARE exact wording**: would need NACHC notified first.
7. **Who owns the billed Google Places key** (an individual's card, a team account, or an institution's). Matching the ~800 sites within 10 miles of the focus ZIPs is about 800 Text Search calls (more with `--refresh`); live display is one Place Details call per shown site.

## Known gaps

- Lanes A, B, C haven't shipped: no LLM rule extraction pipeline (`/extraction`), no `POST /eligibility` (`/engine`,
  `/api`), no production web UI or rule review UI. The demo uses Lane D prototypes.
- Rules cite source ids, not verbatim `source_quote`s yet (needs Lane A).
- `docs/api.md` doesn't yet describe survey v3 statuses (`likely_fit`, `declined`), top 3 or follow-ups.
- Hours missing for most records (WIC, child care, Head Start, NPPES, coordinated entry publish none).
- Thin fit data: languages and LGBTQ+-affirming tags only where an org states them.
- Private child care centers are not listed by design (2026-12-05); families are pointed to the Child Care Aware referral line.
- Engine open items: Early Head Start homeless rule for **expectant** families unverified; WCCC rules for students;
  how to book NEMT rides not sourced.
- Translations: question ids are stable, but no translations (needs a qualified translator).
- Planned Parenthood centers pending (site blocked the builder); Nurse-Family Partnership site list not public.
- Staff languages: 12 of 100 edge-case profiles hit known language gaps (e.g. Marshallese, Mam, Mixteco); no
  checked source lists staff who speak them.
- WIC clinic GIS layer is ~2 years old (flagged stale).

## Suggested next steps (pick by lane)

- **Lane A:** build extraction for the 18 programs' documents into `schema/rule.schema.json` with verbatim quotes;
  compare against `engine_v3.py` rules as ground truth.
- **Lane B:** port `engine_v3.py` into `/engine` behind `POST /eligibility`; update `docs/api.md` (shared contract PR).
- **Lane C:** turn `web/demo/` into the real UI, add click-to-source and the rule review screen; switch to the API.
- **Lane D:** re-score as v8 after round 4 (`rescore-unite-us-benchmark` skill), get the human re-score done,
  fill hours from orgs' own pages.
- **Anyone with an API key:** run PR 17's live check and record the result.
