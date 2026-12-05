# Architecture

## Planned (from day 1) vs. built (end of day 2)

The original plan (README) was: program docs → LLM extraction to rule JSON → quote check → human review → rules
store → deterministic engine → `POST /eligibility` → web UI. Lanes A (extraction), B (engine/API) and C (web) have
**not** shipped their versions yet. Lane D built a working end-to-end prototype that the other lanes can replace
piece by piece:

```
synthetic visit transcript ──► web/demo/extract.py  (Claude drafts intake; every answer has a verbatim quote,
                                                     checked as an exact substring; saved or live mode)
                           ──► navigator confirms each flagged field in the UI
intake (survey v3 fields) ──► evals/persona_experiment/v3/engine_v3.py   (deterministic, 18 programs, no LLM)
                           ──► status per program + rule ids + sources, needs layer, top 3 next steps,
                               dated follow-ups, client text
engine results + services ──► data/services/recommend.py  (deterministic ranking, top 3 places, exclusions
                               with the engine's rule ids, unmet needs, synthetic referral log)
open sources ──► data/services/build.py ──► data/services/out/services.{sqlite,json,csv} + build_report.json
```

`web/demo/pipeline.py` wires the engine and recommender together for the demo page.

## Components

### Intake survey v3
- Spec: `evals/persona_experiment/v3/survey_v3.json` (question text, answers, "why we ask", skip rule, wording
  source). Rendered to `SURVEY_V3.md` by `render_survey.py`, which also checks reading level.
- Shared contract: `docs/intake-fields.md` (adopted in PR 13). `declined` and `not_sure` count as missing info;
  `household_size` is derived from the parts when omitted; income is one `household_income_monthly` (older
  data with earned + other is summed by `normalize()` in the engine).
- Demo field codes: `web/demo/fields.py`.

### Rules engine (`engine_v3.py`)
- `PROGRAMS` lists the 18 program keys. One function per program (`apple_health_pregnancy`, `wic`,
  `basic_food`, `paid_leave`, ...). `evaluate(p)` runs them all; `R(...)` builds a result with status, rule ids,
  note, start date, missing fields and flags.
- Statuses: `eligible_now`, `eligible_later`, `likely_fit` (nonprofit / funding- or slot-limited; contact to
  confirm), `missing_info`, `declined`, `needs_review`, `not_eligible`.
- Income uses FPL tables and program-specific household counts (Apple Health and WIC count the unborn baby;
  Basic Food doesn't). `border()` flags incomes near a line (cliffs).
- `needs()`, `ranked_steps()`, `plan_v3()` give the top 3 next steps ordered by asked needs; `follow_ups()` gives the
  dated schedule; `client_text()` the plain text for the client.
- Rule citations are source ids into `v2/SOURCES_RUN2.md` / `v3/SOURCES_RUN3.md` (and PR 5's manifest, still open).
  Verbatim `source_quote`s per `schema/rule.schema.json` arrive with Lane A.
- Earlier versions: `prototype_engine.py` (run 1, 5 programs), `v2/engine_v2.py` (run 2, 14 programs). Kept for
  reproducibility; don't extend them.

### Services database (`data/services/`)
- `build.py` runs each module in `sources/` (`fetch()` downloads to `raw/`, which is git-ignored; `normalize()`
  returns rows built with `lib/schema.make_record`), plus `curated/*.csv` and `manual/*.csv`.
- `lib/validate.py` drops rows with errors (not WA, unknown tag/county/program, no contact, duplicates) and keeps
  warnings. `lib/enrich.py` fills access/fit fields only from a source or a cited program rule. `lib/burden.py`
  computes the access burden score and badges. `evidence/` applies quote-backed facts from orgs' own pages
  (`characteristics.jsonl`, checked by `evidence/check.py`). `lib/taxonomy.py` holds tags, needs and sectors.
- Outputs in `out/` are committed. `SOURCES.md` is regenerated on every full build from each module's `SOURCE`
  dict and `REJECTED` in `sources/__init__.py`.

### Recommender (`data/services/recommend.py`)
- Input: a personas CSV with engine columns (`<PROGRAM>_status/_note/_sources`) and `services.json`.
- Score = need priority (asked 100 / screened 60 / other 30) + eligibility + distance vs. travel limit + fit
  (language, LGBTQ+ when wanted, free/sliding fee) + access. Direct help outranks hotlines (indirect = 40%).
- Many guards encoded from benchmark and edge-case failures: `TAG_NEEDS` (a site counts only for the need it really
  serves), service-area limits, school-based clinics skipped, survivor services only with a safety need, treatment
  only with substance use, LGBTQIA+-only groups only when asked for, tribal and migrant/seasonal Head Start never.
- Outputs: `site_recs.json/.csv`, `EXAMPLES.md`, `referrals_synthetic.csv`.

### Demo (`web/demo/`)
- `server.py` (stdlib HTTP, port 8765) serves `static/index.html` and `/api/samples`, `/api/fields`,
  `/api/extract`, `/api/plan`. 27 samples: `DEMO-01` plus the 26 benchmark visits.
- Live mode uses `claude-opus-5-5` with a JSON schema (`extract.py`; override with `DEMO_MODEL`). **Live mode has not
  been tested end to end** (needs an API key); PR 17 adds `live_check.py` for that.

### Evals (`evals/`)
- `persona_experiment/`: runs 1–3, 100 synthetic personas each, seeded. Findings in `FINDINGS.md`.
- `site_recs/`: top 3 for the run 3 personas; `edge_cases/` has 100 profiles covering all 39 counties with checks.
- `benchmark_unite_us/`: 26 synthetic visits, our top 3 vs. Unite Us, versions v1–v7.

## Shared contracts
- `schema/rule.schema.json`: the rule format (Lane A output, Lane B input).
- `docs/intake-fields.md`: intake fields.
- `docs/api.md`: `POST /eligibility` (stub). Not yet updated for survey v3 statuses, top 3 and follow-ups.
