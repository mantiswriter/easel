---
name: data-check
description: Check a data source (dataset, web page, PDF, program document) against the project rule before anything from it goes into the repo. Use before adding any resource, program rule or dataset.
---

# Data-check a source

Project rule: commit a source only if it is **official, current, publicly usable under its terms, and says what we
claim**. Record what fails, with the reason. Never skip this, even for "obvious" sources.

## Steps

1. **Is it already decided?** Search before checking:
   `grep -i "<name or domain>" data/services/SOURCES.md data/services/sources/__init__.py evals/persona_experiment/v*/SOURCES_RUN*.md`
   If it is in `REJECTED` or the rejected table, stop and report the existing reason. Known no-gos: WA 211
   (wa211.org), pprs.doh.wa.gov / ccwa.doh.wa.gov (211-licensed), Northwest Harvest map, Google/Yelp/Reddit reviews,
   Emerald City Resource Guide as a data source (discovery only), anything showing 211 record ids.
2. **Official.** Who publishes it? It must be the organization that runs the service, or the government agency that
   administers or lists the program. A directory, aggregator or news article is a *lead*, not a source: follow it to
   the org's own page.
3. **Current.** Find a date (page "last updated", file Last-Modified, PDF header, edition). Note it. Over ~1 year old
   is a warning; mention it. COVID-era wording, past cohorts or dead links fail.
4. **Usable under its terms.** Read the terms of use / legal / policies page and `robots.txt`. Fail if it forbids
   scraping, bulk copying, reuse or redistribution, or requires an agreement. Facts (name, address, phone, hours,
   URL) copied with attribution and a link is our default use. Honor crawl delays.
5. **Says what we claim.** For every value we'll store (service type, eligibility, cost, language, hours, identity
   fit), find the supporting words on the page. Identity fit (LGBTQ+ affirming, culturally specific, faith-based)
   only from the org's own words; never from a name, photo or host building.
6. **Privacy.** No personal names, emails or personal phones; no individuals as rows; tribal programs only from the tribe's own public page, quoting who they serve (members only or open to all);
   no confidential shelter addresses; nothing about real clients.
7. **Record the result.**
   - Passes, services DB: a module's `SOURCE` dict (`status`, `checked_on`, `license`, `terms_note`, `refresh`,
     `check_notes`) or a curated row with `source_url` and `checked_on`. See the `add-service-resource` skill.
   - Passes, program rule: add it to the run's `SOURCES_RUN*.md` (or the source manifest from PR 5) with URL,
     date checked and what it supports.
   - Fails or pending: add an entry to `REJECTED` in `data/services/sources/__init__.py` with `name`, `url`, `why`.
8. **Report** in one table: source, publisher, PASS / PASS (caveat) / FAIL / PENDING, date, terms finding, what it
   supports, link.

Quote the exact words that decided terms and content in your report, so a teammate can verify.
