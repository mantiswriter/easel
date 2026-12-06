# Audit summary: rounds 24 to 32 (2026-12-05 to 2026-12-06)

This page gathers the results of the nine quality-audit rounds into one table, one row per source. The details are in
`AUDIT_ROUND24.md` to `AUDIT_ROUND32.md`. The fixes are in `curated/audit_overrides.csv`, and removed leads are in
REJECTED in `sources/__init__.py`.

**The rules, which were the same in every round:**
- **Address confirmed:** the organization's own page shows the row's street number and street name.
- **Contact confirmed:** the page shows the row's phone, or an organization mailbox is on the organization's site.
- **Own-page link:** the row links to the organization's page for that site. A link was set only where that page
  confirmed the address (or the row has none) and the contact. `source_url` still points to the list the row came
  from.
- **Removed:** only when the organization's own page says the site closed, for true duplicates, or under the tribal
  rule (PR 73) when the tribe's own page doesn't list the program.
- **Not confirmed** doesn't mean closed. Those rows stay, and nothing marks them as checked.
- **Tribal rows:** a row stays only when the tribe's own page lists the program. Who is served is quoted where the
  page says.

## By source

"Rows" is the count in the current build (3,746 rows). The confirmed rates are counted over the rows checked on the
organization's own site, and the "Checked" column gives that number. Where only a sample was checked (round 24), the
row says so.

| Source | Rows | Checked | Address confirmed | Contact confirmed | Own-page links | Removed or merged (why) | Still unverifiable |
|---|---|---|---|---|---|---|---|
| dshs_cso | 51 | 51 | 51/51 (100%) | 51/51 (100%) | 51 | – | – |
| hrsa_health_centers | 443 | 441 | 377/439 (86%) | 358/441 (81%) | 313 | – | 2 rows not checked. The misses are mostly homepages without site pages. |
| hca_first_steps_mss | 131 | 125 | 99/108 (92%) | 111/125 (89%) | 89 | 1 removed (tribal: Lummi MSS not on the tribe's pages) | 6 rows not checked; 14 had no contact found |
| doh_wic_clinics, non-tribal | 180 | 168 | 110/166 (66%) | 122/168 (73%) | 95 | – | 12 have no own site (county health departments, Pregnancy Aid of Snohomish County). Others are on org sites that describe WIC but don't list each site. |
| doh_wic_clinics, tribal | 18 | 27 | 18 confirmed on the tribe's page | 18 | 18 | 9 removed (tribal rule; Isaac's decision, round 27) | – |
| headstart_locator, non-tribal | 251 | 205 | 85/203 (42%) | 171/205 (83%) | 77 | – | 10 Migrant & Seasonal rows (never recommended). Spokane EHS (11) and OCCDA (7) have no website. Denise Louie, Edmonds College, EPIC and Reliable Enterprises were unreachable. EWU Colville EHS gives no Colville address (round 31). |
| headstart_locator, tribal | 22 | 27 | 21 confirmed on the tribe's page | 21 | 21 | 5 removed (tribal rule: Makah, Colville ×4) | Samish (1): robots.txt bars reading |
| dcyf_eceap | 468 | 325 | 163/324 (50%) | 226/325 (70%) | 157 | 1 removed (tribal rule: Swinomish) | 125 small-provider rows have no website. ESD 123, Bellevue, Pierce County and EPIC don't list sites by address. NEWESD (now esd101.net, read in Chrome in round 32) lists 13 of its 18 sites. 6 person-named rows were not checked (address withheld, round 30). |
| cms_rhc | 111 | 103 | 74/103 (72%) | 69/103 (67%) | 55 | – | 6 have no website. Sunnyside Community Hospital (now Astria Health, 7) and Skagit Regional (2) were confirmed in Chrome in round 32. |
| dcyf_strengthening_families | 60 | 42 | no addresses in rows | 30/42 (71%) | 6 | – | 16 have no website. Others name the program only on a homepage. |
| commerce_coordinated_entry | 90 | 73 | 47/70 (67%) | 61/73 (84%) | 9 | 6 merged (same line listed per county); Skokomish dropped in round 24 (tribal) | 13 have no own link; 4 unreachable |
| samhsa_findtreatment | 83 | 69 | 56/68 (82%) | 47/69 (68%) | 11 | 1 removed (closed: EvergreenHealth Monroe Recovery Center, per its own page) | 11 have no own link; 4 unreachable |
| commerce_liheap | 30 | 30 | 20/23 (87%) | 28/30 (93%) | 4 | – | 2 had no contact found |
| wscap_caa | 29 | 28 | no addresses in rows | 23/28 (82%) | 21 | – | Clark County DCS has no own site |
| wsda_efap_leads | 24 | 24 | 16/17 (94%) | 22/24 (92%) | 1 | – | 2 had no contact found |
| seattle_food_committee | 29 | 29 | 25/28 (89%) | 28/29 (97%) | 5 | – | – (St. Vincent de Paul Food Bank confirmed in Chrome, round 32) |
| dshs_dv_programs | 64 | 61 | no addresses (by design: no shelter addresses) | 56/61 (92%) | 1 (the others already link to the program's own page) | 4 dropped off the live DSHS list (round 24) | CIELO ×2 (Facebook only; its own domain now redirects to an unrelated site) and DOVE House (robots.txt). DV Center of Grays Harbor was confirmed in Chrome in round 32. |
| curated, rows without evidence claims | 56 | 55 | 45/47 (96%) | 54/55 (98%) | 10 | – | 1 unreachable |
| curated, rows with evidence claims | 1,221 | 1,102 (rounds 31 and 32) | 663/793 (84%) | 788/1,102 (72%) | 103 | – | 119 have no own site found (small pantries, unnamed clinic-finder rows). Others: site found but no site address or matching contact (DDA offices, non-PP family planning clinics, Green River campuses). Yakima Valley College: robots.txt bars crawlers. Rates are before round 32's Chrome fixes (29 Planned Parenthood rows, YWCA, colleges). |
| nppes_perinatal | 263 | 295 (registry recheck) | matches the live NPI registry | matches the live NPI registry | 0 | 24 removed (billing networks, not places to go); 1 moved; 1 tribal; 6 merged (same practice twice) | No own website for these rows; checked against the federal registry only. 18 home-like addresses withheld. |
| aoc_csap | 44 | 24 of a 30-row sample | no addresses in rows | 21/24 (88%) | 0 | – | Rest not checked site by site. CIELO's link was removed in round 32 (its domain now redirects to an unrelated site). |
| hca_nemt_brokers | 39 | 0 | no addresses in rows | – | 0 | – | Statewide HCA broker list; no per-site page exists |
| doh_cyshcn | 34 | 1 of a 30-row sample | 1/1 | 1/1 | 0 | – | 29 of the 30-row sample have no own page |
| statewide_lines | 5 | 3 | no addresses | 3/3 | 0 | – | 2 have no own page to check |

The row counts add up to 3,746. The tribal and non-tribal lines for WIC and Head Start split one source each.

### How the combined numbers were counted

- **dcyf_eceap** adds up four checks:
  - round 28: providers with 3 or more sites, 114/235 addresses and 177/236 contacts;
  - round 29: smaller providers, 29/82 and 34/82;
  - round 30: tribal rows, 7/7 and 7/7;
  - round 32: NEWESD sites read in Chrome, 13 more addresses and 8 more contacts.
- **cms_rhc** adds up three checks:
  - round 28: 52/89 and 48/89;
  - round 29: the rows round 28 couldn't reach, 12/13 and 11/13;
  - round 29: the Tulalip clinic, on the tribe's page;
  - round 32: Astria (Sunnyside, 7) and Skagit Regional (2), read in Chrome, 9 more each.
- **Tribal rows:** "confirmed" means the tribe's own page lists the program. Phones were switched to the program's
  or front desk's line on that page wherever the list's number was missing or was a named person's line.

## Totals

- **Own-page links:** 1,047 rows now link to the organization's own page for the site.
- **Removed by audit override:** 43 in total.
  - 16 under the tribal rule: WIC 9, First Steps MSS 1, Head Start 5, ECEAP 1.
  - 24 NPPES billing networks.
  - 1 closed site (EvergreenHealth Monroe Recovery Center).
  - 1 moved site (Columbia Birth Center, Kennewick).
  - 1 tribal NPPES row (Skokomish Tribal Council).
- **Merged:** 12 true duplicates.
- **Dropped at the round 24 live re-check:** 4 DV programs no longer on the DSHS list, and the Skokomish coordinated
  entry row.
- **Addresses withheld:** 25. These are:
  - 18 NPPES rows with home-like addresses;
  - 6 ECEAP providers listed under a person's name;
  - 1 YWCA employment site at an emergency shelter (round 32).
- **Phones fixed:** 42. Each now uses a program or front-desk line from the organization's own page.
- **Links removed:** 1 (CIELO: its domain now redirects to an unrelated site).

## What stays unverifiable, and why

- **No organization website:**
  - ECEAP: 125 small providers, mostly single-site centers.
  - Head Start: Spokane EHS (11) and OCCDA (7).
  - Others: 16 Strengthening Families rows, 6 rural clinics and 12 WIC rows.
  - NPPES: rows are checked against the NPI registry only.
- **Sites that block reading:**
  - Samish and Yakima Valley College: robots.txt disallows all.
  - DOVE House: robots.txt disallows our fetcher.
  - Skagit Regional Health and NEWESD render their lists by script. Both were read in Chrome in round 32. ESD 123
    shows no site addresses at all.
- **Sites that don't list each location:**
  - Large school districts and ESDs.
  - Public Health Seattle-King County, Family Health Centers, Virginia Mason Franciscan and Lewis County WIC.
  - Homepage-only health centers.
- **Programs with no per-site page:** NEMT brokers and statewide lines.
- **Dated tribal pages:** the Spokane Tribe's ECEAP eligibility text is from 2020, and Sauk-Suiattle's ECEAP
  application is for 2020-2021. Both rows stay linked because the programs are still listed.

## Limits

- The address match checks the street number and the first street word. A big directory page can match by chance.
- Organization mailboxes are counted per organization, not per site.
- Rates come from the round that checked each group. Later fixes, such as the 27 phone changes, make the current
  contact rate slightly higher than shown.
