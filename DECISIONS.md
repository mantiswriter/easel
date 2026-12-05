# Decisions

Log decisions here, newest first. One line of context, the decision, and who agreed.

| Date | Decision | Why | Who |
|------|----------|-----|-----|
| 2026-12-05 | Team onboarding hub: `CLAUDE.md` "start here" + "where to look", `docs/` hub (overview, architecture, data sources, results, research, status, glossary, working with Claude), and `.claude/skills/` for repeatable workflows; skills are a shared contract | Teammates and their Claude sessions can answer questions and repeat the work from the repo alone | Isaac, PR |
| 2026-12-05 | Crisis pregnancy centers (and groups meeting at them) are left out of the services data pending a team decision | Open question on fit and trust for this population | Pending, team |
| 2026-12-05 | Benchmark against Unite Us (Kaiser's public directory), navigator-picked list as the fair comparison; findhelp not run for now; a human blind re-score is required before external use | Team knows Unite Us from Kaiser; Claude both ran and judged | Isaac |
| 2026-12-05 | Intake contract adopts the needs-first survey v3 fields (`docs/intake-fields.md`): split household and income parts, housing, HVS food screen, `help_wanted` and others; `declined`/`not_sure` mean missing info; old `household_size` and `household_income_monthly` stay and are derived from the parts when omitted | Engine, web and evals need one field list; keeping the old fields avoids breaking existing callers | Isaac, PR |
| 2026-12-04 | Navigator interview summary stays out of the repo; only design lessons are used (needs first, top 3, follow-ups, waitlists) | It names real participants | Isaac |
| 2026-12-04 | Emerald City Resource Guide is a discovery list only; each org is added from its own site | No reuse terms, and King County 2-1-1 helped build it | Isaac (decision card) |
| 2026-12-04 | Tribal programs are link-level only; NPPES individual providers excluded by default | Data sovereignty; individuals often list home addresses | Data thread, PR 7 |
| 2026-12-04 | No WA 211 data (nor the DOH resource search licensed from it), by any method incl. browser; link out to wa211.org instead | wa211.org/policies forbids scraping, reuse and redistribution | Isaac, PR 7 |
| 2026-12-04 | Every source is data-checked (official, current, usable under its terms, says what we claim) before it goes in, with a source list | Project rule | Isaac |
| 2026-12-04 | Service records gain access/fit fields (modality, fit_tags, access_mode, cost, id_required, transit_access, waitlist_status, accepts_apple_health), filled only from a source or cited rule; blank = unknown, and unknown never excludes or lowers a site | "Never guess": a wrong "LGBTQ+ affirming" or "free" is worse than a blank | Isaac (via coordinator), PR |
| 2026-12-04 | Site recommendations are a ranking layer on top of engine results: top 3 by need, eligibility, distance, fit. A site is excluded only when every program it exists for is `not_eligible`, citing the engine's rule ids | Keeps decisions in the engine; the site layer stays explainable | Isaac (via coordinator), PR |
| 2026-12-04 | `community_feedback` comes from our own referral follow-up notes, never copied from Google/Yelp/Reddit (links only) | Those platforms' terms forbid storing reviews | Isaac, PR 9 |
| 2026-12-04 | Deterministic rules engine; no LLM at decision time | Explainable, testable, auditable results | Team |
| 2026-12-04 | Every rule carries a verbatim `source_quote` + `source_doc` + `page` | Click-to-source and reviewer trust | Team |
| 2026-12-04 | Repo split into lanes A–D by folder | Parallel work with few merge conflicts | Team |
