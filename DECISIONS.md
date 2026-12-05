# Decisions

Log decisions here, newest first. One line of context, the decision, and who agreed.

| Date | Decision | Why | Who |
|------|----------|-----|-----|
| 2026-12-05 | Disability: optional community choices for disability (Deaf, blind, autistic or neurodivergent, intellectual or developmental, physical, chronic illness), a `disability_support` need, and an optional `access_needs` question about what makes appointments easier (never a diagnosis). Ranking only | Isaac asked for disability services; asking about needs rather than diagnoses helps more people and avoids labels | Isaac, PR 29 |
| 2026-12-05 | Intake adds optional `community` (ranking only): services whose own page names the chosen community move up; DSHS community-specific DV programs are offered only to people who chose that community. Never used for eligibility, never inferred | Isaac wants people matched to services for their community when relevant; no race/ethnicity question, and guessing a community from language or name would be wrong | Isaac, PR |
| 2026-12-05 | Intake contract adopts the needs-first survey v3 fields (`docs/intake-fields.md`): split household and income parts, housing, HVS food screen, `help_wanted` and others; `declined`/`not_sure` mean missing info; old `household_size` and `household_income_monthly` stay and are derived from the parts when omitted | Engine, web and evals need one field list; keeping the old fields avoids breaking existing callers | Isaac, PR |
| 2026-12-04 | Service records gain access/fit fields (modality, fit_tags, access_mode, cost, id_required, transit_access, waitlist_status, accepts_apple_health), filled only from a source or cited rule; blank = unknown, and unknown never excludes or lowers a site | "Never guess": a wrong "LGBTQ+ affirming" or "free" is worse than a blank | Isaac (via coordinator), PR |
| 2026-12-04 | Site recommendations are a ranking layer on top of engine results: top 3 by need, eligibility, distance, fit. A site is excluded only when every program it exists for is `not_eligible`, citing the engine's rule ids | Keeps decisions in the engine; the site layer stays explainable | Isaac (via coordinator), PR |
| 2026-12-04 | `community_feedback` comes from our own referral follow-up notes, never copied from Google/Yelp/Reddit (links only) | Those platforms' terms forbid storing reviews | Isaac, PR 9 |
| 2026-12-04 | Deterministic rules engine; no LLM at decision time | Explainable, testable, auditable results | Team |
| 2026-12-04 | Every rule carries a verbatim `source_quote` + `source_doc` + `page` | Click-to-source and reviewer trust | Team |
| 2026-12-04 | Repo split into lanes A–D by folder | Parallel work with few merge conflicts | Team |
