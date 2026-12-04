# Source manifest (Washington State)

Every source below was checked on **2026-12-04** for: official publisher, live URL, currency (effective/updated date), public availability and terms of use, and whether the content supports the claims we planned to build on. Full notes and corrections are in [`VERIFICATION.md`](VERIFICATION.md).

**Status key**
- **PASS**: official, current, public; OK to extract rules from.
- **PASS (caveat)**: usable, but read the caveat before extracting.
- **LINK ONLY**: official and public, but used for referral/context, not as a rule source, or too large to commit.
- **UNCERTAIN**: could not confirm content, currency or terms. Do not extract rules until rechecked.
- **REJECTED**: do not use (reason given).

Raw documents are **not committed yet**: the build environment's network could not reach `.wa.gov` hosts directly. Run [`fetch_sources.sh`](fetch_sources.sh) to download the PASS sources into `data/sources/raw/`, then commit the small text/PDF files Lane A needs for verbatim `source_quote` checks.

## Priority demo set

| ID | Source | Agency | URL | Effective / updated | Format | Terms | Status |
|----|--------|--------|-----|---------------------|--------|-------|--------|
| `wac-182-505-0115` | WAC 182-505-0115, Apple Health eligibility for pregnancy and after-pregnancy coverage | WA Legislature / HCA | https://app.leg.wa.gov/wac/default.aspx?cite=182-505-0115 | Effective 2022-06-24 (WSR 22-12-033) | HTML/PDF | Public law | **PASS (caveat)** confirm current text matches the 2024 archive copy we read |
| `hca-income-standards-2026-04` | Washington Apple Health Income and Resource Standards (HCA 19-0096 (04/26)) | HCA | https://www.hca.wa.gov/assets/free-or-low-cost/income-standards-20260401.pdf | Effective 2026-04-01 | PDF | Public state publication | **PASS (caveat)** shows 215% FPL; see 210% vs 215% note |
| `hca-pregnant-individuals` | Pregnant individuals (consumer page) | HCA | https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/pregnant-individuals | No date shown | HTML | Public | **PASS (caveat)** states 210% FPL; page is JS-heavy, body text partly unreadable by fetcher |
| `hca-apc-webinar-2026-03` | FPO and After-Pregnancy Coverage webinar | HCA | https://www.hca.wa.gov/assets/free-or-low-cost/fpo-apc-webinar-march-2026.pdf | March 2026 | PDF | Public | **PASS** supporting: 210% FPL since 2024-11-01; 12-month APC; immigration status does not apply to APC |
| `hca-elig-manual-pregnancy` | Apple Health eligibility manual: pregnant individuals | HCA | https://www.hca.wa.gov/free-or-low-cost-health-care/i-help-others-apply-and-access-apple-health/apple-health-pregnant-individuals | Not shown | HTML | Public | **UNCERTAIN** URL live, but body text not retrievable by our fetcher; open in a browser and save text before use |
| `doh-wic-eligibility` | WIC Eligibility (incl. income guidelines) | WA DOH | https://doh.wa.gov/you-and-your-family/wic/wic-eligibility (alias https://www.doh.wa.gov/WICEligibility) | Income guidelines effective 2026-07-01 | HTML | Public | **PASS** |
| `cfr-7-246-7` | 7 CFR 246.7, WIC certification incl. adjunctive income eligibility (d)(2)(vi) | USDA FNS (federal) | https://www.ecfr.gov/current/title-7/subtitle-B/chapter-II/subchapter-A/part-246/subpart-C/section-246.7 | eCFR current | HTML/XML | Public domain | **PASS** use eCFR, not the Cornell LII mirror we read |
| `wac-388-478-0060` | WAC 388-478-0060, Basic Food income limits and maximum benefits | WA Legislature / DSHS | https://app.leg.wa.gov/wac/default.aspx?cite=388-478-0060 | Table "EFFECTIVE 10/1/2025"; adopted by WSR 26-02-071, effective 2026-02-07 | HTML/PDF | Public law | **PASS (caveat)** 130%/100% limits apply only to households that are *not* categorically eligible (see `wac-388-414-0001`); also, the federal FY2027 COLA took effect 2026-10-01 and the WAC may not show it yet |
| `wsr-26-02-071` | WSR 26-02-071, Basic Food COLA permanent rule | WA Legislature / DSHS | https://lawfilesext.leg.wa.gov/Law/WSR/2026/02/26-02-071.htm | Filed 2026-01-07, effective 2026-02-07 | HTML | Public law | **PASS** |
| `wac-388-414-0001` | WAC 388-414-0001, Basic Food categorical eligibility (200% FPL) | WA Legislature / DSHS | https://app.leg.wa.gov/wac/default.aspx?cite=388-414-0001 | Effective 2023-10-16 (WSR 23-19-056) | HTML/PDF | Public law | **PASS** the main Basic Food income test for most households |
| `dshs-eaz-basic-food-ce` | DSHS EA-Z manual: Categorical Eligibility for Basic Food (200% FPL table) | DSHS | https://www.dshs.wa.gov/book/export/html/823 | Revised 2026-04-01; table 2026-04-01 to 2027-03-31 | HTML | Public | **PASS** |
| `rcw-50a-15-010` | RCW 50A.15.010, PFML eligibility (820 hours in qualifying period) | WA Legislature | https://app.leg.wa.gov/RCW/default.aspx?cite=50A.15.010 | Last amended 2019 c 13 s 2 | HTML/PDF | Public law | **PASS** |
| `pfml-faq-eligibility` | Who is eligible for Paid Family and Medical Leave? | ESD (paidleave.wa.gov) | https://paidleave.wa.gov/question/who-is-eligible-for-paid-family-and-medical-leave-can-part-time-or-seasonal-employees-take-leave/ | No date shown | HTML | Public | **PASS** plain-language companion to the RCW |
| `hca-mss-icm-bg-2026-01` | Maternity Support Services and Infant Case Management Billing Guide | HCA | https://www.hca.wa.gov/assets/billers-and-providers/MSS-ICM-bg-20260101.pdf | Effective 2026-01-01 | PDF | Public | **PASS** |
| `hca-first-steps` | First Steps enhanced services (consumer page) | HCA | https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/first-steps-enhanced-services | Not shown | HTML | Public | **LINK ONLY** body not retrievable; use billing guide for rules |
| `hhs-fpl-2026` | 2026 HHS Poverty Guidelines (Federal Register 2026-00755) | HHS / ASPE | https://www.govinfo.gov/content/pkg/FR-2026-01-15/html/2026-00755.htm | Effective 2026-01-13 | HTML | Public domain | **PASS** |

## Other programs

| ID | Source | Agency | URL | Effective / updated | Format | Terms | Status |
|----|--------|--------|-----|---------------------|--------|-------|--------|
| `wac-388-400-0055` | WAC 388-400-0055, Pregnant Women Assistance (PWA) eligibility | WA Legislature / DSHS | https://app.leg.wa.gov/wac/default.aspx?cite=388-400-0055 | Effective 2020-10-04 (WSR 20-19-006) | HTML/PDF | Public law | **PASS** |
| `dshs-pwa-manual` | DSHS EA-Z manual: Pregnant Women Assistance | DSHS | https://www.dshs.wa.gov/node/665 | Revised 2020-06-11 | HTML | Public | **PASS (caveat)** older than the 2020-10-04 WAC change; cite the WAC |
| `wac-388-400-0005` | WAC 388-400-0005, TANF eligibility | WA Legislature / DSHS | https://app.leg.wa.gov/wac/default.aspx?cite=388-400-0005 | Chapter last updated 2026-07-20 | HTML/PDF | Public law | **UNCERTAIN** section is current, but we did not read its text or TANF income limits |
| `cfr-45-1302-12` | 45 CFR 1302.12, Head Start / Early Head Start eligibility | ACF (federal) | https://headstart.gov/policy/45-cfr-chap-xiii/1302-12-determining-verifying-documenting-eligibility | Page updated 2026-11-19 | HTML | Public domain | **PASS** |
| `dcyf-eceap-smi-2026` | ECEAP State Median Income chart | DCYF | https://dcyf.wa.gov/sites/default/files/pdf/eceap/State-Median-Income-Chart.pdf | Effective 2026-10-01 | PDF | Public | **LINK ONLY** verified and current, but ECEAP is preschool (ages 3 to 4), outside the pregnancy/postnatal scope |
| `dcyf-hv-scan-2019` | Home Visiting Scan (FS_0045) | DCYF | https://dcyf.wa.gov/sites/default/files/pubs/FS_0045.pdf | Fall 2019 | PDF | Public | **REJECTED** for rules: 2019, descriptive only. Need current DCYF/model eligibility docs |
| `dshs-wa-connection` | Washington Connection "Am I Eligible" screener | DSHS | https://www.washingtonconnection.org | No date | Web app | Public | **LINK ONLY** referral/apply link, not a rules source |
| `dshs-hr1-impact-2025` | H.R.1 impact infographic | DSHS | https://www.dshs.wa.gov/sites/default/files/H.R.1%20Impact%20Infographics%20for%20DSHS%20%2810.21.25%29.pdf | Updated 2025-09-25 | PDF | Public | **LINK ONLY** context: federal changes to SNAP and Medicaid noncitizen eligibility and work rules |
| `policyengine-us-wa` | PolicyEngine US, Washington | PolicyEngine (nonprofit) | https://policyengine.github.io/policyengine-us/gov/states/wa/index.html | Living docs | Code/docs | Open source (license not checked) | **UNCERTAIN** WA page lists only the Working Families Tax Credit as modeled; not a citable rule source |

## Supporting data (context, mapping, referral)

| ID | Source | Agency | URL | Effective / updated | Format | Terms | Status |
|----|--------|--------|-----|---------------------|--------|-------|--------|
| `doh-mmrp-2025` | Maternal Mortality Review Panel Report 2025 | WA DOH | https://doh.wa.gov/sites/default/files/2025-10/141-253-MaternalMortalityReviewPanelReport-2025.pdf | October 2025 (latest found) | PDF | Public | **LINK ONLY** |
| `doh-wtn-perinatal` | Washington Tracking Network: perinatal data | WA DOH | https://doh.wa.gov/data-and-statistical-reports/washington-tracking-network-wtn/perinatal-data | Not checked | Web | Public | **LINK ONLY** |
| `doh-prams` | WA PRAMS | WA DOH | https://doh.wa.gov/about-us/topics-a-z/Pregnancy%20Risk%20Assessment%20Monitoring%20System | Not shown | Web | Public pages; data year unknown | **UNCERTAIN** couldn't confirm which data products or years are public |
| `doh-wic-clinic-locator` | WIC clinic locator | WA DOH | https://doh.wa.gov/you-and-your-family/wic | Tool launched 2023-12 | Web app | Public; bulk reuse terms not found | **LINK ONLY** do not scrape |
| `hrsa-health-center-sites` | Health Center Service Delivery and Look-Alike Sites | HRSA (federal) | https://data.hrsa.gov/data/download | Updated regularly | CSV/XLSX | Public domain | **LINK ONLY** filter to WA at build time; don't commit the national file |
| `census-acs5-2024` | ACS 5-Year 2024 (API) | US Census Bureau | https://www.census.gov/data/developers/data-sets/acs-5year/2024.html | 2020 to 2024 estimates | API/JSON | Public; [API terms](https://census.gov/data/developers/terms-of-service.html) require a non-endorsement notice | **LINK ONLY** |
| `hca-eligibility-dashboard` | Apple Health client eligibility data dashboard | HCA | https://www.hca.wa.gov/about-hca/client-eligibility-data-dashboard | Not checked | Dashboard | Public | **LINK ONLY** |
| `wa211` | Washington 211 resource directory | WA 211 (nonprofit) | https://wa211.org | n/a | Web | **Terms prohibit scraping, reuse and redistribution** | **REJECTED** as data. Linking users to wa211.org is fine |
| `help-me-grow-wa` | Help Me Grow WA / ParentHelp123 (WithinReach) | WithinReach (nonprofit) | https://helpmegrowwa.org | Not checked | Web | Not checked | **UNCERTAIN** couldn't open official site or terms; referral link only after recheck |
