# Evidence for "invisible" characteristics

Fees, who is served, languages, eligibility requirements, ID rules and hours are often buried on an
organization's site. This folder holds those facts as **claims with a verbatim quote**, so every value in the
database can be traced to the exact words on the org's own page.

## Workflow

1. **Extract (Claude-assisted, offline).** Read the org's own public pages (never a directory, never 211,
   never a site whose robots.txt or terms forbid it). For each fact, add one line to `characteristics.jsonl`:

   ```json
   {"service_id": "curated:…", "field": "id_required", "value": "no",
    "quote": "not restricted by ID, zip code, or income verification",
    "url": "https://www.freefoodforall.org/about-us.html", "confidence": "high",
    "needs_human_review": false, "extracted_by": "claude", "extracted_on": "2026-12-04"}
   ```

   - `field`: `cost` (free / sliding_scale), `access_mode`, `id_required`, `waitlist_status`, `modality`,
     `fit_tags`, `languages` (list), `populations_served` (list, the org's own words), `culturally_specific_for`
     (list), `eligibility_requirements` (text), `hours` (text), `service_tags` (one taxonomy tag per claim:
     a service the org states on its own site that the source list did not tag, e.g. a community action
     agency's rental assistance; needs the agency's host in `org_sites.csv` when the row's url is the list page).
   - `quote`: copy it exactly from the page. Keep it short (one sentence) and only what supports the value.
   - `confidence`: `high` when the quote states the value directly; `medium` when it clearly implies it;
     `low` when it is a judgment call. Low claims are stored as evidence but **not applied** until a person
     reviews them. Set `needs_human_review: true` for anything sensitive (eligibility rules, fees).
   - Never infer identity fit from a name, a photo, or a host building. Only the org's own words count.
   - **Org-wide facts**: use `"org": "<org name exactly as in the data>"` instead of `service_id` for
     `languages`, `populations_served`, `culturally_specific_for`, `fit_tags` or `cost` when the org's page
     states it for all its sites. It applies to every row of that org whose `url` is on the claim's host.
     Hours and access rules must be claimed per site.
2. **Check (deterministic).** `python3 data/services/evidence/check.py` downloads each page (honoring
   robots.txt, 1 s between requests) and records whether the quote appears verbatim. Pages are not stored,
   only their hash. A PDF (official reports such as the OIC mandated benefits review) is read with pypdf or
   pdftotext when installed, else a small built-in reader (`lib/pdftext.py`); whitespace and line-break
   hyphens are normalized before matching, and the check records `is_pdf` and the file's sha256. A PDF no
   reader can read is skipped and reported (`pdf_unreadable`), never passed.
3. **Build.** `build.py` applies a claim only if the quote was found, robots allowed it, the URL is on the
   org's own site (same host as the row's `url` or `source_url`, or a host listed for the row's `org` in `org_sites.csv`, e.g. kingcounty.gov for the county's WIC clinics whose dataset url is the state WIC page), the value is valid, and confidence is high
   or medium. It never overwrites a value from the source dataset. Each applied value appears in the row's
   `evidence` column with its quote and URL. `build_report.json` → `evidence` shows accepted, pending and
   rejected claims and field coverage before/after.
