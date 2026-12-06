# Round 29 quality audit (2026-12-06)

This round is quality only: no new rows or programs. It covered three things:

1. The 27 tribal Head Start rows and the Tulalip rural health clinic row, each checked on the tribe's own public page.
2. The 223 ECEAP rows from providers with 1 or 2 sites, checked on the provider's own site.
3. The rural health clinic rows that round 28 couldn't reach.

The scoring rule is unchanged: a link changes only when the organization's own page shows the address and the
contact. Fixes are in `curated/audit_overrides.csv`.

## 1. Tribal Head Start and the Tulalip clinic

These rows come from the federal Head Start locator and the CMS rural health clinic list. Under the tribal rule (PR
73), a tribal program is a row only when the tribe's own public page lists it.

Each tribe's site was crawled. Pages that block our fetcher but whose robots.txt allows access were read in Chrome.
Following the coordinator's brief, which applies Isaac's decision on the tribal WIC rows, confirmed rows are kept and
linked, and unconfirmed rows are removed with the reason in REJECTED.

### Kept and linked (22 rows)

| Row | Tribe's page | What it shows |
|---|---|---|
| Tulalip Early Head Start | tulaliptribes-nsn.gov (Betty J. Taylor Early Learning Academy) | address, phone, program |
| Tulalip Health Clinic (rural health clinic) | tulaliphealthsystem.com | address, phone |
| Chehalis Tribal Head Start and Early Head Start | chehalistribe.org | address, phone, program |
| Nooksack Everson and Deming Head Start (2) | nooksacktribe.org early childhood page | address, phone, program |
| Squaxin Island Early Head Start | squaxinisland.org child development center page | address, phone, program |
| Lower Elwha Head Start | elwha.org Children's House of Learning | address, phone, program |
| Quileute Head Start | quileutetribe.com early childhood page | address (8 By-Yak Loop), program |
| Nisqually Birth-to-Five Head Start | nisqually-nsn.gov Head Start page | program; the footer gives the tribe's address |
| Muckleshoot Early Learning Academy | muckleshoottribalschool.org MELA Head Start page (Chrome) | address, program. **Phone changed** to the front desk number, (253) 876-3056; the list had 876-3156 |
| Muckleshoot Child Development Center | muckleshoot.nsn.us center page (Chrome) | address. **Phone changed** to the center's number, (253) 288-2044 |
| Lummi Early Learning Center | libc-earlylearning.org (Lummi Indian Business Council) | address, program |
| Lummi Teen Parent Child Development Center, Lummi Home Base (2) | libc-earlylearning.org programs page (Chrome) | program; site addresses not on the page |
| Quinault Head Start and Early Head Start, Taholah (2) | quinaultindiannation.com directory (Chrome) | Headstart department and number |
| Queets Head Start | quinaultindiannation.com Queets Offices page | address (219 Qui-Nailth) |
| Yakama Nation Head Start, Wapato and White Swan (2) | yakama.com Head Start page and the tribe's Head Start application | program and both centers |
| Port Gamble S'Klallam ECEP | pgst.nsn.us early childhood page | program (Head Start and Early Head Start); address not on the page |
| Suquamish Marion Forsman-Boushie Early Learning Center | suquamish.nsn.us contact page | address. **Phone changed** to the center's number, (360) 394-8578; the list had 394-8579 |
| Spokane Tribe Head Start | spokanetribe.com Head Start page and the tribe's Head Start application | program and address (6208 Agency Loop Road). **Phone changed** to the program number on the application, (509) 258-7229 |

**Other phone changes:**
- **Lummi (3 rows):** changed to the Early Learning Program's main line, (360) 312-2444. One of the list's numbers is a
  named staff member's line on the site.
- **Quinault (3 rows):** changed to the Headstart number in the tribe's directory, (360) 276-8211 ext. 4320.
- **Yakama (2 rows):** changed to the Head Start contact number on the tribe's page, (509) 985-8137.

Phones were taken only from program or front-desk lines, never from a named person's line.

### Removed (5 rows), with the reason in REJECTED

| Row | Why |
|---|---|
| MMC Makah Head Start | makah.com names no Head Start program |
| Colville Omak, Nespelem and Inchelium Head Start, and Keller Early Head Start (4) | colvilletribes.com lists "Head Start" in its menu, but that link opens the general contact page, with no Head Start sites or phone |

### Kept, not linked (1 row): Samish Longhouse Preschool

samishtribe.nsn.us disallows all crawlers in robots.txt, so it was not read. A search engine's index of the tribe's
page shows it lists the Longhouse Preschool with the row's phone. The row is left as it was, for the team to decide.

### Who is served

The pages that say who is served describe income eligibility and don't limit it to members:
- **Quileute:** low-income children and families.
- **Nisqually:** families below the federal poverty line.

No eligibility claims were added this round.

### Not removed, for the team

Under PR 73, these may need the same check:
- **Tribal ECEAP rows from the DCYF list (8):** Chief Leschi, Tulalip, Suquamish, Lummi, Spokane Tribe, Sauk-Suiattle,
  Swinomish and Squaxin Island.
  - The Lummi, Spokane Tribe, Squaxin, Suquamish and Tulalip programs were seen on the tribes' pages in this round.
  - Sauk-Suiattle, Swinomish and Chief Leschi were not checked.
- **Two non-tribal Head Start rows that round 28's filter skipped:**
  - Rural Resources Colville: the address is on its early childhood page, but the phone isn't.
  - EWU Colville Early Head Start: not found on EWU's pages.

## 2. ECEAP rows from smaller providers (223 rows, 183 providers)

Each provider's website was found by checking likely web addresses. A site counted only if its title named the
provider, and links were set only where the site showed the row's address and contact.

| Rows | Website found | Checked | Address found | Phone found | Contact (phone or email) | Links changed |
|---|---|---|---|---|---|---|
| 207 (excluding tribal and person-named providers) | 82 | 82 | 29/82 | 17/82 | 34/82 | 18 |

- **125 rows have no website we could find.** Most of these are single-site child care centers and family homes.
- **Many school districts list their schools by name without addresses on the pages we could read.**

**For the team:** about 6 ECEAP "providers" are named after a person, for example family child care homes. These rows
may carry a home address. CLAUDE.md's no-individuals rule may apply to them. They were not checked or changed.

## 3. Rural health clinics left over from round 28

Five more hospital websites were found and confirmed: Summit Pacific, Coulee Medical Center, Quincy Valley, Odessa
Memorial and Willapa Harbor. Three Rivers (Brewster Clinic), Columbia Basin Hospital, Garfield County and Newport were
also reached.

13 rows were checked, 13 addresses or phones were found, and 10 links changed.

Still not confirmed:
- **Sunnyside Community Hospital (7 rows):** sunnysidehospital.org doesn't resolve.
- **Skagit Regional Health (2 rows):** its location list loads by script.

## Checks

- Services tests: 88 OK. Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark: no top-3 changes.
- Build: 3,747 rows (5 removed), all audit overrides applied (none missing).

## Limits

- "Not found" means the site doesn't list it. It does not mean the site is closed.
- Tribal rows were removed only where the tribe's own pages were readable and didn't list the program.
