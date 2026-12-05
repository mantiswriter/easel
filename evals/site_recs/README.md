# Site recommendations for synthetic personas (Lane D)

The top 3 nearby service sites for each of the 100 run 3 personas (PR 6), plus the programs each person is
clearly not eligible for, with the engine's rule ids. Synthetic personas only; no real EHR or transcripts.

```
python3 data/services/recommend.py \
  --personas evals/persona_experiment/v3/results/synthetic_wa_personas_run3_100_with_eligibility.csv \
  --out-dir evals/site_recs
```

(The personas file is in PR 6. Until it merges, pass its path from that branch.)

| File | What |
|---|---|
| `EXAMPLES.md` | Three personas written out: top 3, unmet needs, clearly-not-eligible programs with rule ids |
| `site_recs.json` / `.csv` | All 100 personas |
| `referrals_synthetic.csv` | One `sent` referral per recommendation with a 7-day follow-up date, in the `referrals` table format (`data/services/lib/referrals.py`). No feedback notes are invented |

## How ranking works

Deterministic, no LLM. Program eligibility comes from the rules engine output; the recommender only ranks sites.

- **Need priority**: something the person asked for = 100, a need their screening answers suggest = 60, a need
  met by a program they qualify for but didn't mention = 30. Needs and their programs come from engine_v3's
  needs layer.
- **Eligibility**: eligible now 30, likely fit 15, open to anyone 20, eligible later 10, unsure 5.
- **Distance**: in-person sites get up to 30 points, falling to 0 at the person's travel limit (no car 5 km,
  transit 15, rideshare 20, car 40), and lose 40 past it. Phone lines get 20. A site with no map point is placed
  at its ZIP or county midpoint and marked approximate.
- **Fit**: staff speak the person's language +15; LGBTQ+ affirming when the person wants it +20 (required) or +10
  (preferred); free or sliding fee +5. Unknown never subtracts.
- The 3 picks are spread across needs and kinds of place.

**Excluded** means clearly ineligible: every program a site exists for (WIC clinic, Early Head Start, ride broker,
coordinated entry) is `not_eligible` for this person. The engine's note and rule ids come along. Tribal and
migrant/seasonal Head Start are never recommended: we don't screen for those statuses, and tribal data stays
link-level.

## Results (run 3, 100 personas)

- 98 get 3 sites and 2 get 2. In 74 of the 75 personas who asked for something, a top-3 site meets a need they asked for.
- 130 exclusions, each with rule ids.
- Gaps (needs asked for with no site the person qualifies for in our data): time off work 9, phone and internet 7, utilities 6,
  housing 2 (coordinated entry needs a housing crisis), food 1, baby supplies 1. Most are program-only needs
  (PFML, Lifeline, LIHEAP) with no local site, or areas outside Seattle with no food bank or diaper bank data yet.
- Fit data is thin: only Gay City is tagged LGBTQ+ affirming (21 personas require it), and staff languages come
  only from FindTreatment.gov and hand-checked rows. Those fields stay blank until a source states them.

## Direct vs indirect matches

A site meets a need **directly** when it gives the help itself (a food bank for food). A hotline or navigator that only helps people apply (`enrollment_help`, `refers`, `resource_navigation`) meets it **indirectly**. Ranking gives indirect matches 40% of the points, so a generic line takes a slot only when no direct site covers that need. Each pick lists `needs_met_directly`.

On the 100 run 3 personas (before → after this change): asked needs met directly by the top 3 went from 76% to 89%; top-3 picks that directly meet an asked need went from 45% to 52%; Help Me Grow picks dropped from 42 to 9. Asked needs met at all (direct or indirect) went from 97% to 95%.

Follow-up after the benchmark re-score: a mutual aid group's rent or utility help now counts as indirect (it is small and depends on donations), and school-based health centers (named for a school, or HRSA location setting "Co-located with School") are skipped because they mainly serve their own students. A site that meets directly a need a hotline covered only indirectly gets 70% of the points. Run 3 after this: asked needs met directly 87%, met at all 94%; top-3 picks that directly meet an asked need 52%.
