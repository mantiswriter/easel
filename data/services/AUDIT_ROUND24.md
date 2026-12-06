# Round 24 quality audit (2026-12-05)

This round added no new resources. It checked rows already in the database, then fixed or removed the ones that failed.
Fixes are in `curated/audit_overrides.csv` and applied by `lib/audit.py` at build time. Removed sites and their reasons are in REJECTED (`sources/__init__.py`).

## What was checked

1. **All 295 `nppes_perinatal` rows** against the live NPI Registry API.
2. **A live re-download of 13 list sources**, compared with what we had.
3. **A sample of 725 rows** checked on the organization's own website:
   - the 158 NPPES rows whose registry record was last updated before 2024;
   - about 30 random rows per other source, or every row for small sources.
4. **189 groups of rows** that share a phone number and an address, reviewed for duplicates.
5. **Tags on 100 random rows**, compared with their evidence.

Rules for the own-site check (Isaac's rule for this round):
- **Address passes** if the organization's own current page still gives that address. Rows with no street address are not scored on address.
- **Contact passes** if the page shows the row's phone number **or** an organization mailbox (info@, intake@ and similar).
- "Not found" means the page we could reach did not show the fact. It does not mean the fact is wrong. Many misses are homepages or general pages, not location pages.
- Pages were read with our fetcher, which follows robots.txt. A few sites that block the fetcher but allow access in robots.txt were read in Chrome.

## Results by source

Rates are "found / scored".

| Source | Sampled | No own page to check | Own page fetched | Address found | Phone found | Org email found | Contact (phone or email) found |
|---|---|---|---|---|---|---|---|
| aoc_csap | 30 | 1 | 24 | n/a | 17/24 (71%) | 9/24 (38%) | 21/24 (88%) |
| cms_rhc | 30 | 30 | 0 | n/a | n/a | n/a | n/a |
| commerce_coordinated_entry | 30 | 3 | 24 | 17/21 (81%) | 19/24 (79%) | 8/24 (33%) | 20/24 (83%) |
| commerce_liheap | 30 | 0 | 29 | 18/23 (78%) | 26/29 (90%) | 12/29 (41%) | 27/29 (93%) |
| curated | 30 | 0 | 30 | 22/22 (100%) | 23/23 (100%) | 10/30 (33%) | 24/30 (80%) |
| dcyf_eceap | 30 | 30 | 0 | n/a | n/a | n/a | n/a |
| dcyf_strengthening_families | 30 | 18 | 11 | n/a | 8/8 (100%) | 4/11 (36%) | 8/11 (73%) |
| doh_cyshcn | 30 | 29 | 1 | 1/1 (100%) | 1/1 (100%) | 0/1 (0%) | 1/1 (100%) |
| doh_wic_clinics | 30 | 18 | 10 | 5/10 (50%) | 5/10 (50%) | 5/10 (50%) | 10/10 (100%) |
| dshs_cso | 30 | 0 | 30 | 0/30 (0%) | 0/30 (0%) | 0/30 (0%) | 0/30 (0%) |
| dshs_dv_programs | 30 | 0 | 30 | n/a | 20/30 (67%) | 15/30 (50%) | 25/30 (83%) |
| hca_first_steps_mss | 30 | 0 | 30 | 3/26 (12%) | 3/30 (10%) | 0/30 (0%) | 3/30 (10%) |
| hca_nemt_brokers | 30 | 30 | 0 | n/a | n/a | n/a | n/a |
| headstart_locator | 30 | 29 | 1 | 0/1 (0%) | 0/1 (0%) | 1/1 (100%) | 1/1 (100%) |
| hrsa_health_centers | 30 | 5 | 21 | 8/21 (38%) | 9/21 (43%) | 6/21 (29%) | 13/21 (62%) |
| nppes_perinatal | 158 | 158 | 0 | n/a | n/a | n/a | n/a |
| samhsa_findtreatment | 30 | 6 | 23 | 18/23 (78%) | 15/23 (65%) | 5/23 (22%) | 17/23 (74%) |
| seattle_food_committee | 29 | 0 | 27 | 22/26 (85%) | 20/26 (77%) | 10/27 (37%) | 25/27 (93%) |
| statewide_lines | 5 | 2 | 3 | n/a | 3/3 (100%) | 2/3 (67%) | 3/3 (100%) |
| wscap_caa | 29 | 21 | 8 | n/a | 6/8 (75%) | 4/8 (50%) | 8/8 (100%) |
| wsda_efap_leads | 24 | 0 | 24 | 15/17 (88%) | 20/24 (83%) | 11/24 (46%) | 21/24 (88%) |

How to read the table:
- **No own page to check:** the row's only link is a state list or registry page, not the organization's own site. These rows were checked against their source list instead; see "Live list re-check" below.
  - `cms_rhc`, `dcyf_eceap`, `hca_nemt_brokers` and `nppes_perinatal` have no own-site links.
  - For 8 NPPES practices we searched the web by hand. Most had no website of their own, only NPI lookup sites, which we don't use.
- **`dshs_cso` is 0%** because its link is washingtonconnection.org, which lists no office addresses or phones. The rows match DSHS's current office list.
- **`hca_first_steps_mss` is low** because most links go to an agency homepage, not a page about the MSS site. The rows match HCA's current provider list.
- **`hrsa_health_centers` misses** are mostly the same homepage case.
  - One real address error was found and fixed: CBHA Wahluke is at 601 Government Way. Its WIC row was fixed too.

## NPI Registry (all 295 `nppes_perinatal` rows)

- All 295 NPIs are still active. Every row's address and phone matched the live registry record.
- **24 rows removed as billing networks, not places to go:**
  - Private Healthcare Facilities: 10
  - National Birth Centers: 7
  - Edge Medical Services: 4
  - Community Birth Group: 3

  Each lists many WA addresses under one billing office, and the organization's own site shows no clinic at them.
- **Columbia Birth Center Kennewick removed.** It moved to Richland in 2022, and the Richland site is already a row.
- **18 rows had their address withheld:** the registry gives an apartment, a unit or a PO Box with no suite, which is likely a home. Phone and city are kept.
- **6 merges:** the same practice registered under two NPIs or two spellings, such as The Birthing Inn and "The Birthing Inn, Pllc".

## Live list re-check (13 sources re-downloaded)

- Every source still lists the same sites, except **`dshs_dv_programs`**:
  - 4 programs dropped off the DSHS list and were removed (Atlantic Street Center, New Beginnings, Somali Family Safety Task Force, Interim CDA).
  - ADWAS was renamed.
  - API Chaya, ReWA, Multi-Communities, Consejo and Salvation Army DV programs were added from the current list.
- **`commerce_coordinated_entry`:**
  - Skokomish Tribal Council was removed. Tribal programs are link-only.
  - Rows with the same intake line listed once per county were merged into one row covering every county they serve. This applied to Benton DHS, HHN/Link Transit, SAGE, Chelan Valley Hope, BMAC Dayton and the VOA line.
  - Tacoma Community House's phone was corrected to the one on its own homepage.

## Duplicates (189 groups sharing phone and address)

- **12 groups were true duplicates** (same service at the same place) and were merged. The merged row keeps the union of tags, languages and evidence, and lists the old ids in `attributes.merged_ids`.
- **The other groups are different services at one site**, so they stay separate rows. Examples: a health center's medical, WIC and dental rows, or a public health building with WIC and First Steps.
  - The recommender already shows one place only once (`_same_place`).

## Tag spot-check (100 random rows)

- **One systematic error:** HRSA health center sites named as dental, WIC or behavioral health sites were tagged `primary_care`.
  - 43 sites are now tagged `dental_care` or `mental_health` plus `health_center`, based on the site's own name in the HRSA file.
- The other tags were supported by the row's evidence or by its source's documented mapping.

## New: organization email

- Added an optional `email` field, for organization mailboxes only.
  - 78 mailboxes were found on organizations' own pages, and each was verified by an evidence claim.
  - Named people's emails are refused by the evidence check and fail validation.

## Flagged, not changed

- **4 WIC rows from the DOH WIC list are run by tribes:** SPIPA, Quileute, Yakama Nation and Lower Elwha. They come from a state list, not a tribal source. The team should decide whether link-only applies to them.
- **McKinley Indian Mission food pantry is a Presbyterian mission, not a tribal program.** It stays a row. An older REJECTED note calls it tribal.

## Limits

- 380 of the 725 sampled rows had no own-site link, so only their list or registry record was checked. This includes all 158 NPPES rows.
- A 30-row sample per source gives a rough rate, not a census.
- The own-site check tests what a page says today. It cannot tell whether a phone number is answered.
