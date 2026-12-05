# Edge-case profiles for site recommendations

50 synthetic profiles (fictional people) that check the recommender on edge cases and county coverage:
the 9 smallest or most rural counties, unsheltered vs housed, a 16-year-old, a veteran, pregnancy loss,
private vs Apple Health insurance, a child with a disability, LGBTQ+ affirming care required, a Dari speaker,
substance use, no needs asked, already on Basic Food, twins with paid leave.
EDGE-26 to 50 add one profile in each of the other 18 counties (so all 39 are covered) and more edge cases: a family
shelter resident, a Vietnamese speaker, an unsheltered 17-year-old, a high-income person asking for food, six needs at
once, phone and internet only, an employee eligible for paid leave, and an undocumented person needing coverage.

```
python3 evals/site_recs/edge_cases/run.py
```

Runs engine_v3 and `data/services/recommend.py` on each profile and writes `intake.csv`, `recs.json` and
`RESULTS.md`. Exits 1 if any check fails.

- Per-profile checks are in `personas_src.py` (`expect`): needs that must be met (or met directly), tags and
  programs that must not appear, and fit or language a pick must have.
- General rules run on every pick: travel limit, never tribal or migrant Head Start, survivor services only with
  a safety need, treatment only with substance use, no school-based clinics, veteran-only and homelessness-only
  sites only for those people.
- `known_gap` marks a check we expect to miss because the county has no such site yet. It is reported, not failed.
  When a data round fills the gap, remove it from `known_gap` so the check guards it.
- Warnings (same organization twice, an asked need met only by a hotline) are listed but don't fail.
