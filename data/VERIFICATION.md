# Verification report: Washington program sources

Checked 2026-12-04. Method: web search to find the official publisher, then a fetch of each page or PDF to read dates and key text. Where only a mirror (Cornell LII, Justia) or an archive copy could be read, that is noted and the official URL is listed for the final download.

Limits of this check:
- `app.leg.wa.gov` was not fetched directly. The WAC/RCW text was read from the Legislature's own `lawfilesext.leg.wa.gov` files (current chapter, archive copies and WSR filings). Before extracting quotes, download the current text with `fetch_sources.sh` and diff it against the notes below.
- Several HCA web pages render their body with JavaScript, so our fetcher saw only menus. PDFs from HCA read fine.
- Numbers below were read by a summarizing fetcher. Lane A must still confirm every `source_quote` verbatim against the downloaded file.

## Claims checked

| # | Claim (from planning notes) | Result | Evidence |
|---|-----------------------------|--------|----------|
| 1 | Apple Health pregnancy and 12-month postpartum coverage are in WAC 182-505 | **Confirmed.** WAC 182-505-0115: a person covered on the last day of pregnancy stays continuously eligible for 12 months starting the month after the pregnancy ends; others can apply during that 12-month period. Effective 2022-06-24 (WSR 22-12-033). | WAC 182-505-0115 (2024 archive text); HCA APC webinar, March 2026 |
| 2 | Income limit for pregnancy coverage | **Corrected.** Limit rose from 193% to **210% FPL on 2024-11-01** (SSB 5580, SPA 24-0048, WSR 24-19-024). HCA's income standards chart effective 2026-04-01 lists **215% FPL** ($2,860/mo for 1, unborn child counted). 215% is most likely 210% plus the standard 5% MAGI disregard (the same chart describes FPO as 265% "including a 5% income disregard"). This is an inference: Lane B should treat the chart's monthly dollar amounts as the screening threshold and cite the chart. | HCA income standards 2026-04-01; HCA pregnant individuals page; WSR 24-19-024 |
| 3 | Some pregnant people are covered regardless of immigration status | **Confirmed.** WAC 182-505-0115 says people who don't meet citizenship/immigration or SSN requirements can still qualify on income. HCA's APC webinar says immigration status does not apply to After-Pregnancy Coverage. | WAC 182-505-0115; HCA APC webinar |
| 4 | WIC adjunctive eligibility via Apple Health / Basic Food | **Confirmed, with correction.** The rule is federal: 7 CFR 246.7(d)(2)(vi). Applicants on SNAP (Basic Food), TANF or Medicaid are income-eligible, and so is a member of a family where a pregnant woman or infant gets Medicaid. The DOH page only says such households "may be eligible", so cite the CFR for the rule. | 7 CFR 246.7 (read via Cornell LII; use eCFR); DOH WIC Eligibility |
| 5 | WIC income guidelines are current | **Confirmed.** DOH table effective **2026-07-01**: household of 1 is $2,461/mo, 4 is $5,088/mo; count each unborn child. Matches 185% of the 2026 HHS guideline ($15,960 x 1.85 = $29,526/yr). DOH also states U.S. citizenship is not required. | DOH WIC Eligibility; HHS 2026 guidelines |
| 6 | Basic Food rules are in WAC 388 | **Confirmed.** WAC 388-478-0060. Gross limit 130% FPL, net 100%. Current WAC table is labeled **EFFECTIVE 10/1/2025** (1 person $1,696 gross / $1,305 net; 4 people $3,483 / $2,680), adopted by WSR 26-02-071, effective 2026-02-07. **Flag:** the federal FY2027 adjustment took effect 2026-10-01 and we did not find a WA rule filing for it yet, so these figures may be one year behind. Recheck DSHS before demo. The Cornell copy shows the older 10/1/2024 table: **rejected as a source.** | WSR 25-21-055; WSR 26-02-071 |
| 6a | Basic Food income test (added after review) | **Corrected.** Washington uses categorical eligibility: a household with countable income **at or under 200% FPL** is categorically eligible, which waives the gross income, net income and resource tests (WAC 388-414-0001, effective 2023-10-16). DSHS table for 2026-04-01 to 2027-03-31: 1 person $2,660/mo, 4 people $5,500/mo. The 130%/100% limits in item 6 apply only to households that aren't categorically eligible, such as a member disqualified for an Intentional Program Violation or a head of household disqualified for work requirements. Categorical eligibility doesn't guarantee benefits: other rules (immigrant status, work requirements) still apply. The first version of this report used 130% as the main limit, which was wrong for most households. | WAC 388-414-0001 (2024 archive text); DSHS EA-Z manual, Categorical Eligibility for Basic Food, revised 2026-04-01 |
| 7 | Basic Food immigrant rules unchanged | **Flag.** DSHS says federal H.R.1 (2025) narrows SNAP eligibility for many lawfully present immigrants and expands work requirements. Don't encode immigrant SNAP eligibility from older docs. | DSHS H.R.1 infographic, updated 2025-09-25 |
| 8 | TANF/WorkFirst rules are in WAC 388 | **Partly confirmed.** WAC 388-400-0005 is current (chapter updated 2026-07-20). We did not read its text or the TANF income/payment standards. **Uncertain.** | WAC 388-400 chapter index |
| 9 | Pregnant Women Assistance is in WAC 388 | **Confirmed.** WAC 388-400-0055 (not -0065). Must be pregnant and *not* eligible for TANF/SFA, meet TANF income/resource rules, WA residency, citizenship/alien status rules. Effective 2020-10-04 (WSR 20-19-006). | WAC 388-400-0055; DSHS EA-Z manual |
| 10 | PFML eligibility is based on hours worked | **Confirmed.** RCW 50A.15.010: at least **820 hours in employment during the qualifying period**. The ESD FAQ says "about 16 hours a week ... over the last year" and that part-time, seasonal and multi-employer hours count. Exclusions (federal workers, tribal and self-employed opt-in) were **not** verified. | RCW 50A.15.010; paidleave.wa.gov FAQ |
| 11 | First Steps (MSS/ICM) is an HCA program | **Confirmed.** Billing guide effective **2026-01-01**. MSS: client must have Apple Health (CN, MN, ABP or state-funded) and be within the "maternity cycle" defined in WAC 182-533-0315. ICM: from the day after the maternity cycle ends through the last day of the month of the infant's first birthday; infant must have Apple Health and live with a parent. The maternity-cycle length itself was not read; get WAC 182-533-0315. | HCA MSS/ICM billing guide 2026-01-01 |
| 12 | DCYF home visiting (NFP, Parents as Teachers) | **Partly confirmed, source rejected.** The only DCYF eligibility summary found is the 2019 Home Visiting Scan (NFP: first child, low income, first visit by week 28). Too old to cite for rules. Need current DCYF or model documents. | DCYF FS_0045 (Fall 2019) |
| 13 | Early Head Start | **Confirmed.** 45 CFR 1302.12: pregnant women and children under 3 qualify if income is at or below the poverty line, family gets public assistance, child is homeless, or child is in foster care. Page updated 2026-11-19. | headstart.gov |
| 14 | ECEAP | **Confirmed but out of scope.** ECEAP is preschool for 3 and 4 year olds. Current SMI chart is effective 2026-10-01. Not a pregnancy/postnatal program. | DCYF SMI chart |
| 15 | Washington Connection screener | **Confirmed.** DSHS points to an "Am I Eligible" option on WashingtonConnection.org and says only an application decides eligibility. Use as an apply link. | DSHS |
| 16 | PolicyEngine covers WA | **Mostly not confirmed.** PolicyEngine's WA page lists only the Working Families Tax Credit as implemented. Federal SNAP/WIC/Medicaid logic may exist but was not checked for WA specifics. Not a citable source for our rules. | policyengine.github.io |

## Rejected or uncertain

| Item | Decision | Reason |
|------|----------|--------|
| Cornell LII copy of WAC 388-478-0060 | Rejected | Third-party mirror showing the outdated 10/1/2024 table |
| DCYF Home Visiting Scan 2019 | Rejected for rules | Outdated (2019) and descriptive |
| WA 211 directory data | Rejected | Terms allow personal, non-commercial use only and prohibit scraping, reuse and redistribution |
| HCA eligibility manual pregnancy page | Uncertain | URL is live but body text could not be read by our fetcher |
| WAC 388-400-0005 (TANF) | Uncertain | Not read in detail |
| WA PRAMS | Uncertain | Couldn't confirm which data products or years are public |
| Help Me Grow WA (WithinReach) | Uncertain | Couldn't open the official site or its terms |
| PolicyEngine US | Uncertain | WA coverage limited; license not checked |

## Before the demo

1. Run `fetch_sources.sh`, commit the downloaded rule texts, and have Lane A verify quotes against them.
2. Recheck Basic Food standards for the 2026-10-01 federal adjustment.
3. Get WAC 182-533-0315 (maternity cycle) for First Steps time windows.
4. Find current DCYF home visiting eligibility documents if home visiting stays in the demo.
