# Sources checked for run 3 (2026-12-04)

These add to `../v2/SOURCES_RUN2.md` and PR #5's `data/SOURCES.md`. Each source was checked to confirm it is official (or the tool's own publisher), current, usable under its terms, and that it says what we use it for. Pages were read through a web fetcher because the container could not download them. Lane A must still confirm verbatim quotes against downloaded copies before any rule JSON cites them.

**Not committed:** the navigator interview summary that motivated run 3. It names real people, so it stays out of the repo. Run 3 uses only what it taught us about design (needs first, waitlists, top 3, doubled-up housing, older multi-kid families).

## Programs added in run 3

| ID | Program | Publisher | URL | Date / currency | What we use | Status |
|---|---|---|---|---|---|---|
| `dcyf-wccc` | Working Connections Child Care | DCYF | https://dcyf.wa.gov/services/earlylearning-childcare/getting-help/wccc | Live page | Income at or below 60% of state median income; parent in an approved activity (work, school, job search); families experiencing homelessness can get care for up to 12 months at no cost; apply via Washington Connection | **PASS** |
| `dcyf-wccc-copay-2026` | WCCC income table | DCYF | https://www.dcyf.wa.gov/sites/default/files/pdf/copay_calculation_table.pdf | Effective 2026-10-01 | 60% SMI monthly lines by family size (2: $4,991 to 8: $10,130) | **PASS** |
| `wac-182-546-5300` | Apple Health rides (NEMT) | WA Legislature (current-WAC folder) | https://lawfilesext.leg.wa.gov/Law/WAC/WAC%20182%20%20TITLE/WAC%20182%20-546%20%20CHAPTER/WAC%20182%20-546%20-5300.htm | WSR 16-12-022 | The agency "pays for nonemergency transportation for WAH clients" to covered services | **PASS (caveat)**: from the current-WAC folder, not app.leg.wa.gov |
| `hca-nemt` | NEMT consumer page | HCA | https://www.hca.wa.gov/free-or-low-cost-health-care/i-need-medical-dental-or-vision-care/transportation-services-nonemergency | Live URL | Client link only | **LINK ONLY**: page body could not be read, so no claims rely on it |
| `headstart-homeless-faq` | Early Head Start and homelessness | Office of Head Start (HHS) | https://www.headstart.gov/family-support-well-being/article/faqs-about-serving-families-experiencing-homelessness | Updated 2026-12-02 | McKinney-Vento definition includes families "sharing the housing of other persons due to loss of housing, economic hardship, or a similar reason" (doubled-up). Homeless children are categorically eligible, no income verification; programs may reserve up to 3% of slots | **PASS (caveat)**: the FAQ does not say how this applies to expectant families, so those results carry the flag `expectant_family_homeless_rule_unverified` |
| `commerce-coordinated-entry` | Housing: coordinated entry | WA Commerce | https://www.commerce.wa.gov/?p=74544 | Live page | Homeless housing is accessed through local coordinated entry with standardized prioritization | **PASS (caveat)**: no county contact list on the page; modeled as *likely fit*, waitlist common |
| `wa-gov-housing` | Housing help guide | WA.gov | https://wa.gov/how-to-guides/housing-assistance | Live page | Points people to 211 and local coordinated entry sites. Used as the client link | **PASS** |
| `doh-cyshcn` | Children and Youth with Special Health Care Needs | WA DOH | https://www.doh.wa.gov/CYSHCN | Live page | Serves children from birth to adulthood with special health care needs through local coordinators. No income criteria shown | **PASS (caveat)**: modeled as *likely fit* when a child has a special health need |

## Survey wording sources

| Item | Source | Terms | Status |
|---|---|---|---|
| Hunger Vital Sign, 2 items | Hager et al., *Pediatrics* 2010. Item text confirmed in Cutts and Cook, *Am J Public Health* 2017 (https://pmc.ncbi.nlm.nih.gov/articles/PMC5637690/) | CMS AHC citation sheet (https://cms.gov/priorities/innovation/media/document/ahcm-screening-tool-citation, current as of Sept 2021): "Any organization can use this screening question, as long as they cite the item appropriately." | **USED**, adapted to spoken first person and cited in `survey_v3.json` |
| PRAPARE housing and transportation items | NACHC | Same CMS sheet: use is allowed "as long as they reach out to the screening question author to notify them" (prapare@nachc.org). The PRAPARE terms page could not be read | **NOT USED**. Our own wording instead. If the team wants the exact items, someone should notify NACHC first |
| AHC living situation item 2 | Nuruzzaman et al., 2015 | Citation only (same CMS sheet) | **NOT USED**. We needed the doubled-up category explicitly, so the housing question uses McKinney-Vento categories in our own words |
| Kaiser BSHS | Kaiser Permanente | Not a public validated instrument with clear reuse terms | **NOT USED** |
| AAP screening resources | American Academy of Pediatrics | Page says "Free" but the site is "all rights reserved" | **NOT USED** |
