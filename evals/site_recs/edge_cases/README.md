# Edge-case profiles for site recommendations

100 synthetic profiles (fictional people) that check the recommender on edge cases and county coverage:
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

EDGE-51 to 100 move the spread closer to real users: 15 in King (Rainier Valley, Tukwila, Auburn, Kent, Renton, Bellevue,
Kirkland, Lake City, Shoreline, Enumclaw, Vashon, Des Moines, White Center, Central District, Capitol Hill), 6 Pierce,
5 Snohomish, 3 Spokane, 3 Clark, 2 each in Thurston, Kitsap, Yakima and Whatcom, Benton and Franklin, and 8 other
counties; 27 postpartum, 19 pregnant, 3 not sure, 1 pregnancy loss; 16 languages (Somali, Tigrinya, Marshallese,
Amharic, Chinese, Korean, Mam, ASL, Tagalog, Russian, Ukrainian, Arabic, Mixteco, Punjabi, Pashto, Spanish);
uninsured, not sure, TRICARE and private with the infant on Apple Health; doubled up, hotel or motel, shelter and
declined housing; undocumented, DACA, recent green card, refugee, parole and declined immigration; multiple jobs,
students, self-employed with and without paid leave opt-in; a 17-year-old on her own, ages 40+, twins and triplets,
high-risk pregnancy, recovery, partner violence with women-only staff, LGBTQ+ preferred and required, halal and
kosher diets; and profiles with five needs, none asked but positive screens, or mostly declined answers.

- Per-profile checks are in `personas_src.py` (`expect`): needs that must be met (or met directly), tags and
  programs that must not appear, and fit or language a pick must have.
- General rules run on every pick: travel limit, never tribal or migrant Head Start, survivor services only with
  a safety need, treatment only with substance use, no school-based clinics, veteran-only and homelessness-only
  sites only for those people.
- `known_gap` marks a check we expect to miss because the county has no such site yet. It is reported, not failed.
  When a data round fills the gap, remove it from `known_gap` so the check guards it.
- Warnings (same organization twice, an asked need met only by a hotline) are listed but don't fail.

## Scoring with the benchmark rubric

```
python3 evals/site_recs/edge_cases/score_ours.py   # after run.py
```

Scores our top 3 on all profiles with the rubric from `evals/benchmark_unite_us/score.py` and writes `scores.csv`
and `SCORES.md`. Access, language, contact, eligibility-shown and source are computed the same way. Need match and
eligibility were rater judgments in the benchmark; here they are rule-based proxies (an upper bound). There is no
Unite Us column: its terms of service forbid collecting its listings without written consent, so the run stopped
before any search.
