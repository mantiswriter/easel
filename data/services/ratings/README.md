# Organization quality ratings (Lane D)

A separate, additive table of **official** quality ratings for rows in the WA services database,
keyed by `services.id`. It does not change `services.sqlite` or any source module.

What is in it (880 rows, see [SOURCES.md](SOURCES.md) for every check):

| rating_type | Applies to | Rows | What it says |
|---|---|---|---|
| `hrsa_quality_badges` | HRSA health center sites | 441 | HRSA's 2026 Community Health Quality Recognition badges for the health center organization (e.g. Quality Leader Silver, Advancing HIT), or "none earned" |
| `hrsa_prenatal_early_entry` | HRSA health center sites | 439 | From UDS 2025 Table 6B: prenatal patients that year and the share who started care in the first trimester, or "prenatal care by referral only" |
| `early_achievers` | DCYF licensed child care centers | 0 | **Unused since PR 52** removed the `dcyf_child_care` rows from the services database. The snapshot and code stay, so the ratings come back if those rows return. |

**Not here, on purpose:** review text from Google, Yelp, Reddit, Facebook, GreatNonprofits or BBB, and
Charity Navigator or Candid ratings. Their terms forbid storing it, or need a paid key (see SOURCES.md).
Navigators can still read public reviews through `services.review_links`.

## Run it

```bash
python3 data/services/ratings/build_ratings.py                  # reads data/services/out/services.json + snapshots/
python3 -m unittest discover -s data/services/ratings/tests     # no network
```

Outputs in `out/`: `org_ratings.csv`, `org_ratings.json`, `ratings.sqlite` (tables `org_ratings`,
`rating_sources`, `rejected_rating_sources`).

```sql
ATTACH 'data/services/ratings/out/ratings.sqlite' AS r;
SELECT s.name, s.city, o.label, src.caveat
FROM services s
JOIN r.org_ratings o ON o.service_id = s.id
JOIN r.rating_sources src ON src.id = o.source_id
WHERE s.county = 'Yakima';
```

## Showing these to a navigator

- Show `label` with the source name and `as_of`, and the source's `caveat` on hover or in small print.
- HRSA numbers are for the **whole health center organization**, not the single clinic site.
- No rating is not a bad rating: most child care centers outside Early Achievers and every
  non-HRSA, non-DCYF row simply have nothing here.
- Do not rank or hide services by these ratings without a team decision (log it in DECISIONS.md).

## Refreshing the snapshots

The cloud sandbox cannot reach data.hrsa.gov or data.wa.gov, so `snapshots/` holds the extracted WA rows.
SOURCES.md lists the exact files, fields and SHA-256 of each snapshot. To refresh: re-extract the same
columns from the source files named there, keeping the same column layout, then rerun the build.
