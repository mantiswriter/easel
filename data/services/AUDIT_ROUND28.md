# Round 28 quality audit (2026-12-06)

This round is quality only: no new rows or programs, and no rows removed. It ran the own-site check on five more
sources:
- DSHS Community Services Offices (CSOs)
- CMS rural health clinics
- DCYF Strengthening Families programs
- Head Start sites
- ECEAP sites, largest providers first

The rules are the same as rounds 24 to 27:
- **Address passes** if the organization's own page shows the street number and street name.
- **Contact passes** if the page shows the row's phone, or an organization mailbox is on the organization's site.
- A link changes only when the new page is on the organization's own site and shows the address and the contact.
- Rows that aren't found are **not confirmed**. They are removed only when the organization's own page says the site
  closed.

**No page said a site had closed, so nothing was removed.** Two pages say an administrative office moved: EOCF and
BrightSpark. In both cases the row already has the new address. Fixes are in `curated/audit_overrides.csv`.

## Results

| Source | Rows | Checked | Address found | Phone found | Org email on site | Contact (phone or email) | Links changed |
|---|---|---|---|---|---|---|---|
| dshs_cso | 51 | 51 | 51/51 | 51/51 | – | 51/51 | 51 |
| cms_rhc | 111 | 89 | 52/89 (58%) | 42/89 (47%) | 10/89 | 48/89 (54%) | 35 |
| dcyf_strengthening_families | 60 | 42 | no addresses in rows | 17/17 | 23/42 | 30/42 (71%) | 6 |
| headstart_locator | 278 | 203 | 84/201 (42%) | 122/200 (61%) | 80/203 | 170/203 (84%) | 76 |
| dcyf_eceap (providers with 3+ sites) | 469 | 236 | 114/235 (49%) | 131/236 (56%) | 131/236 | 177/236 (75%) | 124 |

In total, 292 links changed.

### DSHS CSOs

Each office has its own page on dshs.wa.gov (`/location/<office>`). All 51 pages show the row's address and the
statewide phone line, (877) 501-2233. Each row now links to its office's page instead of the Washington Connection
home page.

The address matcher missed Pierce North (1949 S State St) because it skips the word "State" as a route word. That
page was checked by eye, and the round's check script now handles "State St".

### CMS rural health clinics

These rows had no link. Each organization was matched to its own website.
- **Read in Chrome:** Arbor Health, Prosser Memorial Health and Lincoln Hospital block our fetcher, but their
  robots.txt allows access. Their location pages confirmed all 10 of their rows' addresses and 9 of their phones.
- **Couldn't read (15 rows):** the hospital districts behind Coulee Medical Center, Summit Pacific, Skagit Regional
  Health, Garfield, Quincy, Columbia Basin, Odessa, Willapa Harbor, Three Rivers and Newport. Either we couldn't find
  the right site address, or the site blocks our fetcher and renders its location list by script.
- **No organization website found (6 rows):** four small private practices, Mid-Valley Community Clinic, and Okanogan
  County PHD 4.
- **Sunnyside Community Hospital (7 rows):** not confirmed. The likely domain belongs to an unrelated business.
- **Phone misses:** these are mostly clinic lines that differ from the hospital's main number shown on the site.

### Strengthening Families

40 of the 60 rows linked to the DCYF services PDF. Each row was checked on its organization's own site for the
program it names (Parents as Teachers, Nurse-Family Partnership, ParentChild+, and so on). 28 sites name the program.

Six rows now link to the organization's own page, because that page names the program and the site has a phone or
an org mailbox:
- Catholic Charities Central Washington
- CISC
- El Centro de la Raza
- Child Care Action Council
- First Step Family Support (2)

Other rows where the program was named kept the PDF link, because their only match was a homepage with no contact, a
sitemap or a history page. 16 rows have no organization website we could find.

### Head Start

Each provider's own site was checked, largest first. The best results:
- EOCF: its locations page confirms 35 of its 36 Head Start and ECEAP rows.
- Inspire Development Centers: its own locations page confirms 37 of its 40 Head Start and ECEAP rows.
- Chelan-Douglas Child Services, Mid-Columbia Children's Council, Kent Youth and Family Services, Rural Resources.

Many large providers don't list each classroom's address: Tacoma Public Schools, PSESD, Skagit Valley College, Lower
Columbia College, Olympic ESD and Snohomish County.

**Not checked (39 rows):**
- **Tribal Head Start (27 rows).** These come from the federal Head Start locator. Under the tribal rule (PR 73), a
  tribal program needs the tribe's own page, and tribal Head Start is never recommended. They were not checked here
  and are left for the team to decide.
- **Migrant & Seasonal Early Head Start (10 rows).** Never recommended.
- **2 rows caught by the filter by mistake:** one EWU Early Head Start row and one Rural Resources row.

The Tulalip rural health clinic row (CMS list) was also not checked, for the same tribal reason.

- **No website found:** Spokane Early Head Start (11), Okanogan County Child Development Association (7).
- **Unreachable:** Denise Louie, Edmonds College, EPIC and Reliable Enterprises. These sites refuse our fetcher, have
  a certificate error, or we couldn't find the right address.

### ECEAP

This round covered the 39 providers with 3 or more sites: 246 of the 469 rows. The other 223 rows belong to
providers with 1 or 2 sites and are left for a later round.
- **Spokane Public Schools (36 rows):** its preschool page loads by script, so it was read in Chrome. The page names
  a PreK classroom at 34 of the schools and gives the row's phone (509-354-5640) and an org mailbox. Those 34 rows
  link to it, but the page doesn't give school addresses. The "Montessori" and "Camp Adams" rows aren't on the page.
- **School districts:** school directory pages confirmed many rows in Federal Way, Everett, Auburn, Clover Park and
  others.
- **Not confirmed:** ESD 123, NEWESD, Bellevue and Pierce County don't list ECEAP sites by address. EPIC's site (10
  rows) couldn't be found.

## Checks

- Services tests: 88 OK. Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark: no top-3 changes.
- Build: 3,752 rows, all audit overrides applied (none missing), 868 links set in total.

## Limits

- Org mailboxes are counted per organization, not per site.
- The address match checks the street number and the first street word. A big directory page can match by chance:
  some school district links go to a district-wide directory or attendance-area page, not a page about the school.
- Org website addresses for rural hospitals and Head Start providers were looked up, then checked on the site
  itself. A link was set only where the site showed the row's address and contact.
- "Not found" means the site doesn't list it. It does not mean the site is closed.
