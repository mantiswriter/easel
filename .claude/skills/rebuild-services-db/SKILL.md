---
name: rebuild-services-db
description: Rebuild the WA services database (data/services/out) from source modules and check the build report. Use after changing sources, curated rows, enrichment or evidence, or to refresh downloads.
---

# Rebuild the services database

```bash
python3 -m unittest discover -s data/services/tests          # fixtures only, no network
python3 data/services/build.py --fetch                       # download everything (needs .wa.gov/.hhs.gov access; a laptop works)
python3 data/services/build.py                               # rebuild from cached raw/ downloads
python3 data/services/build.py --reuse-out                   # no raw cache (fresh clone / cloud): reuse rows from out/services.json
python3 data/services/build.py --fetch --only a,b            # just some sources
python3 data/services/build.py --strict                      # CI: non-zero exit on fetch failure or rejected record
```

Notes:
- `raw/` is git-ignored; `out/` and `SOURCES.md` are committed. Some cloud sandboxes block state hosts; failed
  sources are reported and the rest still build. If a source fails to fetch, prefer `--reuse-out` over committing
  a build that silently lost rows.
- Never pass a real referrals file. `--referrals` accepts only synthetic `SYN...` ids, and the published build
  passes none.

Check `data/services/out/build_report.json`:
- `total_records` (3,746 after PR 84), `counties_covered` (39), `errors` (must be empty), `fetch_errors`,
  `per_source`, `issue_counts` (warnings like stale data are expected for WIC), `field_coverage`, `evidence`.
- Compare with the previous build (`git diff --stat data/services/out/`); explain big drops.

Then run `python3 evals/site_recs/edge_cases/run.py` (0 fail expected) and, if recommendations changed, the
`rescore-unite-us-benchmark` skill.
