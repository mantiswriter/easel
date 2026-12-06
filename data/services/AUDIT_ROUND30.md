# Round 30 quality audit (2026-12-06)

This round is quality only: no new rows or programs. It covered three things:

1. The 8 tribal ECEAP rows from the DCYF list, each checked on the tribe's own public page.
2. The 6 ECEAP rows whose provider is listed under a person's name.
3. A summary of every audit round, by source: `AUDIT_SUMMARY.md`.

Fixes are in `curated/audit_overrides.csv`.

## 1. Tribal ECEAP rows

Under the tribal rule (PR 73), a tribal program is a row only when the tribe's own public page lists it. Following
the coordinator's brief, confirmed rows link to the tribe's page and unconfirmed rows are removed with the reason in
REJECTED.

### Kept and linked (7 rows)

| Row | Tribe's page | What it shows | Who is served (quoted where the page says) |
|---|---|---|---|
| Chief Leschi ECEAP | Chief Leschi Schools' Tribal Preschool / ECEAP page. The Puyallup Tribe's page also names ECEAP at Chief Leschi Schools. | address, phone, ECEAP | **Puyallup tribal members only:** "for Puyallup Tribal members who are four years old by August 31st". Added as an `eligibility_requirements` claim. |
| Tulalip ECEAP, Betty J. Taylor Early Learning Academy | tulaliptribes-nsn.gov BJTELA page | address, academy phone, preschool program. **Phone changed** to the academy's number, (360) 716-4250. | Not stated |
| Suquamish, Marion Forsman-Boushie Early Learning Center | suquamish.nsn.us services directory | address, center phone, ECEAP enrollment. **Phone changed** to (360) 394-8578; the list's 394-8585 isn't on the site. | Families in the tribe's service area. Added as a claim. |
| Lummi Indian Nation Child Care | libc-earlylearning.org | address, Head Start/ECEAP program. **Phone changed** to the program's main line, (360) 312-2444. The list's 312-2447 is a named staff member's line. | Not stated |
| Spokane Tribe of Indians ECEAP | spokanetribe.com Early Learning Center page | the ECEAP classroom at 232 E Lyons Ave, phone | The page's eligibility text is dated 2020, so no claim was added. |
| Sauk-Suiattle Tribe | sauk-suiattle.com Education Department page; its departments page gives the address | ECEAP preschool, address. **Phone changed** to the tribe's main office, (360) 436-0131. The list's number is the Education Director's line. | Not stated. Its ECEAP application on the page is for 2020-2021. |
| Squaxin Island Child Development Center | squaxinisland.org Early Head Start and ECEAP page | address, phone, ECEAP | Open beyond members: income, special education, risk factors, or tribal member or descendant. Added as a claim. |

The three claims were checked with `evidence/check.py`: all three quotes were found on the pages. The tribes' hosts
were added to `evidence/org_sites.csv`.

### Removed (1 row), with the reason in REJECTED

| Row | Why |
|---|---|
| Swinomish Tribal ECEAP, 17275 Reservation Road, La Conner | swinomish-nsn.gov was read in Chrome; it refuses our fetcher, but its robots.txt allows access. The site describes a Toddler and Preschool program serving members, but names no ECEAP, no site address and no phone. A site search for ECEAP finds nothing. |

## 2. ECEAP providers listed under a person's name (6 rows)

The DCYF list names the licensee as the provider for six child care centers. For each row:
- **The street address is withheld.** City, ZIP and phone are kept, as for the 18 NPPES home-like addresses
  (`blank_address`).
- **The organization is now the center's name**, using a new `set_org` action, which has a test.

The row names were already center names, so they didn't change.

| Row | Organization now |
|---|---|
| Taylor Tots Gleed; Taylor Tots Child Care Center Inc (2) | Taylor Tots |
| Blessings Early Learning Center | Blessings Early Learning Center |
| Bilingual Child Care Center LLC | Bilingual Child Care Center LLC |
| Rise And Shine Early Childhood Center | Rise And Shine Early Childhood Center |
| Valencia's Early Learning Center | Valencia's Early Learning Center |

No personal name from these providers is left in `out/` or any tracked file. The raw download, which isn't committed,
still has them.

## Checks

- Services tests: 89 OK (one new). Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark: no top-3 changes. One persona's candidate count drops by one, from the removed
  Swinomish row.
- Build: 3,746 rows, all audit overrides applied (none missing).
