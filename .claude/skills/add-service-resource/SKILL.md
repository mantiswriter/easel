---
name: add-service-resource
description: Add an organization, a few sites, or a whole new source (dataset or list) to the WA services database in data/services, with the data check, tests and rebuild. Use when asked to add resources, fill a county or need gap, or add a new dataset.
---

# Add a resource to the services database

Read `data/services/README.md` (§ Record schema, § Add a source) first. Lane D owns `data/`; check
`docs/status.md` for another branch working in `data/services/` (e.g. a resources round) and coordinate first.

## 0. Check it
Run the `data-check` skill on every source. Only PASS (or PASS with caveat) goes in. Record failures in `REJECTED`
(`data/services/sources/__init__.py`) with the reason.

## A. One-off organizations (most common)
1. Add a row to `data/services/curated/services.csv` (same columns as existing rows). Rules:
   - `source_url` = the org's own page that states the facts; `checked_on` = today (ISO date).
   - `service_tags`: tags from `lib/taxonomy.py` only. `programs`: `program_id:relation` with relation
     `delivers | enrollment_help | ask_about_subsidy | refers`, program ids from `engine_v3.PROGRAMS`.
   - `sector`: `nonprofit | mutual_aid | government | tribal` only when the org says so; else blank.
   - Leave unknown fields blank (hours, cost, languages, fit_tags...). Never guess.
   - Never add a private child care center or preschool. Child care rows are only free or public programs (Head Start,
     Early Head Start, ECEAP, subsidy help, referral lines).
   - No free theatre, dance, arts or recreation rows (Isaac, 2026-12-05; tag `free_recreation` is retired).
   - Phone/online services limited to some counties: fill `service_area`.
2. For hidden facts (fees, languages, ID rules, populations served) add quote-backed claims to
   `data/services/evidence/characteristics.jsonl` (format in `evidence/README.md`), then run
   `python3 data/services/evidence/check.py`.

## B. A whole new source (dataset, official list)
1. Copy a module in `data/services/sources/` (e.g. `doh_wic_clinics.py` for a download, `doh_cyshcn.py` for a
   transcribed PDF). Fill `SOURCE` (id, name, publisher, url, license, terms_note, refresh, checked_on,
   check_notes, status), `fetch(raw_dir)` (save with `save_raw`) and `normalize()` returning `make_record(...)` rows.
   Drop personal names/emails at fetch time.
2. Add new tags to `lib/taxonomy.py` (and to `TAG_NEEDS` in `recommend.py` if a tag should only meet certain needs).
3. Add the module name to `ORDER` in `sources/__init__.py`.
4. Add fixtures in `data/services/tests/fixtures/<source_id>/` with a `.meta.json`, and a test in
   `tests/test_build.py`.

## Build and verify
```bash
python3 -m unittest discover -s data/services/tests
python3 data/services/build.py --fetch --only <source_id>   # new source; needs internet to the host
python3 data/services/build.py --reuse-out                   # or full rebuild without raw caches
python3 evals/site_recs/edge_cases/run.py                    # must stay 0 fail
```
- Look at `data/services/out/build_report.json`: `errors` must be empty; check `per_source`, `issue_counts`,
  `field_coverage`. A full build (no `--only`) regenerates `SOURCES.md`.
- If a known gap is now filled, remove it from `known_gap` in `evals/site_recs/edge_cases/personas_src.py`.
- Spot-check recommendations for a persona in that county (see `evals/site_recs/README.md`) for wrong picks
  (wrong need, out of area, a group for a population the person isn't in).

## Commit
Commit the module/CSV, `out/`, `SOURCES.md`, tests. In the PR say: what was added, counts, what was rejected and
why, edge-case result. If the benchmark could move, suggest a re-score (`rescore-unite-us-benchmark`).
