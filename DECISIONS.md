# Decisions

Log decisions here, newest first. One line of context, the decision, and who agreed.

| Date | Decision | Why | Who |
|------|----------|-----|-----|
| 2026-12-05 | Intake adds ranking-only fields to cover the Kaiser screener's domains: `financial_strain`, `rent_late_12mo`, `home_problems`, `transport_barrier_daily`, `followup_preference`, and `help_wanted` codes home_repair_safety, legal_help, employment, social_connection, caregiver_support, pet_care, none_right_now. Kaiser wording is not copied; financial strain and housing quality use the AHC HRSN items under CMS's cite-only terms | Kaiser's screener checks domains we skipped (home safety, money strain, daily rides, loneliness, caregiving); none of these change eligibility (0 status changes on the 100 run-3 personas) | Isaac, PR |
| 2026-12-05 | Intake contract adopts the needs-first survey v3 fields (`docs/intake-fields.md`): split household and income parts, housing, HVS food screen, `help_wanted` and others; `declined`/`not_sure` mean missing info; old `household_size` and `household_income_monthly` stay and are derived from the parts when omitted | Engine, web and evals need one field list; keeping the old fields avoids breaking existing callers | Isaac, PR |
| 2026-12-04 | Service records gain access/fit fields (modality, fit_tags, access_mode, cost, id_required, transit_access, waitlist_status, accepts_apple_health), filled only from a source or cited rule; blank = unknown, and unknown never excludes or lowers a site | "Never guess": a wrong "LGBTQ+ affirming" or "free" is worse than a blank | Isaac (via coordinator), PR |
| 2026-12-04 | Site recommendations are a ranking layer on top of engine results: top 3 by need, eligibility, distance, fit. A site is excluded only when every program it exists for is `not_eligible`, citing the engine's rule ids | Keeps decisions in the engine; the site layer stays explainable | Isaac (via coordinator), PR |
| 2026-12-04 | `community_feedback` comes from our own referral follow-up notes, never copied from Google/Yelp/Reddit (links only) | Those platforms' terms forbid storing reviews | Isaac, PR 9 |
| 2026-12-04 | Deterministic rules engine; no LLM at decision time | Explainable, testable, auditable results | Team |
| 2026-12-04 | Every rule carries a verbatim `source_quote` + `source_doc` + `page` | Click-to-source and reviewer trust | Team |
| 2026-12-04 | Repo split into lanes A–D by folder | Parallel work with few merge conflicts | Team |
