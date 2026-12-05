# Quality ratings: source list

Every source was checked on 2026-12-05 for: official publisher, currency, terms that allow storing and
showing it in a free, non-commercial prototype, and that it says what we use it for.

## Used (PASS)

Note: since PR 52 (2026-12-05) removed DCYF licensed child care centers from the services database, the Early Achievers source matches no rows and produces no ratings. It still passed the data check and is kept for if those rows return.

| Source | Publisher | Terms | Currency | Snapshot |
|---|---|---|---|---|
| [CHQR badges](https://data.hrsa.gov/topics/health-centers/chqr), file `CHQR_Badge_Data.xlsx`, sheet "2026 CHQR Data", WA rows | HRSA Bureau of Primary Health Care | U.S. federal government work, public domain; free public download, no key | Dashboard says "Data as of 12/31/2025"; 2026 badge sheet is the newest | `snapshots/hrsa_wa_uds2025_chqr2026.tsv` (column `badges`) |
| [UDS awardee data](https://data.hrsa.gov/data/download?titleFilter=Uniform+Data+System), file `H80-2025.xlsx`, sheets HealthCenterInfo and Table6B (lines 0, 6, 7a-9b), WA rows | HRSA Bureau of Primary Health Care | Public domain; HRSA releases UDS free to the public under FOIA (5 U.S.C. 552(a)(2)(D)). Usage note: reprocessed data is the user's responsibility | 2025 reporting year; page "Updated: 7/30/2026"; annual | same file (columns `ref_only`, `L6`-`L9b`) |
| [HRSA site file](https://data.hrsa.gov/DataDownload/DD_Files/Health_Center_Service_Delivery_and_LookAlike_Sites.csv) (already used by `hrsa_health_centers`): grant number and Health Center Name, WA rows | HRSA | Public domain | Rebuilt daily; read 2026-12-05 | `snapshots/hrsa_wa_site_file_names.tsv` (crosswalk only) |
| [DCYF Licensed Childcare](https://data.wa.gov/d/was8-3ni8) fields `eaparticipation`, `earating` (already used by `dcyf_child_care`) | WA DCYF via data.wa.gov | data.wa.gov: free to use for most any purpose | Rows updated 2026-11-06; posted monthly | `snapshots/dcyf_early_achievers_2026-11-06.csv` (enrolled providers only) |

### Does it say what we claim?

- **Early entry into prenatal care** is computed the way HRSA does: (line 7a + 7b) / line 6. Checked against
  HRSA's own WA state Table 6B page (2025): 12,444 + 1,249 of 16,766 = 81.67%, which HRSA shows as 81.67%.
  The 5 centers with line 0 = True match HRSA's "Prenatal care provided by referral only: Yes = 5".
  HRSA prints small counts as `--`; then only a lower bound (line 7a / line 6) is given and labeled "at least".
- **CHQR badges** are copied as Yes/No per badge column. HRSA says they recognize awardees that "made notable
  achievements in the areas of access, quality, health information technology, and health outcomes" using the
  most recent UDS data. They describe the organization, not each site.
- **Early Achievers** (DCYF rating-system page): Level 2 is quality improvement; Levels 3 to 5 are earned through
  an on-site assessment of the learning environment and teacher-child interactions. "3+" is shown as DCYF labels it.
- Matching: HRSA sites join on the HRSA grant number through the site file's own Health Center Name (all 443 WA
  sites match; One Community Health, 2 sites, has no 2025 UDS or 2026 CHQR row). Child care joins on famlinkid.

### Integrity

The snapshots were extracted in a browser from the files above on 2026-12-05 (the sandbox cannot reach these
hosts). The SHA-256 of the extracted text was computed at the source and matched the committed file:

| File | SHA-256 |
|---|---|
| hrsa_wa_uds2025_chqr2026.tsv | be8a4cf7f7716b7ab2f135fe135d84693a8acfc185604e1b2a6fd7eda7fca12b |
| hrsa_wa_site_file_names.tsv | 3efd45846f1cd39a7da7c636d20b8f58c9696ce700799d8aa08818cd31d7d30f |
| dcyf_early_achievers_2026-11-06.csv | 811af7ead7a3864e8f3a50a8ab0c48f0adf9224521bc8518ba2cbd877762502d (built from an extract whose hash, aebbb172...c6b142, matched data.wa.gov's API output) |

## Rejected or needs a sign-up (not used)

| Source | Why not |
|---|---|
| GreatNonprofits reviews | Terms (updated 2023-01-01): noncommercial personal use only; no scraping, copying, distributing or public display without written consent. Partner API exists but terms and price are by request. |
| Charity Navigator website | Terms (updated 2022-11-01) forbid robots/data mining and republishing without written consent. |
| Charity Navigator API | Would allow display and caching of ratings with "Powered by Charity Navigator", but needs a registered key on a **paid monthly tier** (terms updated October 2026). Needs Isaac to sign up. Covers only IRS-registered charities, so most of our government-listed sites would get nothing. |
| Candid (GuideStar) API and Seals | API terms (updated 2026-09-07) forbid storing or republishing Candid data and building a database from it except for internal use. A free tier exists, but the storage ban still applies. Seals measure transparency, not service quality. |
| BBB | Site terms: personal non-commercial use only, no republication or aggregation. API needs an approved registration and paid subscription, and complaints/reviews are internal use only. |
| Google, Yelp, Facebook, Reddit | Already decided (DECISIONS.md 2026-12-04): links only via `review_links`, never stored text. |
| DCYF Child Care Check (inspections, complaints) | Official, but there is no open dataset; only per-provider web pages. Not scraped. Navigators can look a provider up there. |
