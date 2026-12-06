# Round 31 quality audit (2026-12-06)

This round is quality only: no new rows or programs. It starts the own-site check of the 1,221 curated rows that
have evidence claims. Isaac asked for those rows next, near three ZIPs first:
- 98118, Seattle's Rainier Valley
- 98003, Federal Way
- 98948, Toppenish

**This round covers the 347 rows within 30 km of those ZIPs.** The other 874 rows are round 32. This round also
checks the two Colville Head Start rows that round 28's filter skipped.

The rules are the same as rounds 24 to 30:
- **Address confirmed:** the organization's own page shows the street number and street name.
- **Contact confirmed:** the page shows the row's phone, or the site has an organization mailbox.
  - This round counts a mailbox only if it is a general one (info@, contact@, office@, frontdesk@, intake@, help@,
    admin@ and similar) on the organization's own domain.
  - Program staff mailboxes such as careers@, honors@ or helpdesk@ don't count. This rule is stricter than earlier
    rounds.
- **A link changes only when it improves the row.**
  - The new page must show the address and the contact.
  - The row's link pointed at a list page, such as the DOH clinic finder, the Commerce weatherization list or the
    WCLC directory, or at a bare homepage.
  - A row that already links to its program page on the organization's own site keeps that link, even when the
    address shows on another page of the site.
- **Removed:** only when the organization's own page says the site closed. No page said so this round.

Fixes are in `curated/audit_overrides.csv`.

## Results: the 347 rows near 98118, 98003 and 98948

| Rows | Org site found | Checked | Address confirmed | Phone confirmed | Contact confirmed (phone or general mailbox) | Links changed |
|---|---|---|---|---|---|---|
| 347 | 326 | 326 | 279/307 (91%) | 227/267 (85%) | 246/326 (75%) | 33 |

The other 15 links set this round are outside the 30 km circle. Of the 48 links in total:
- 14 are Peninsula Community Health Services rows elsewhere in Kitsap and Mason, confirmed on the same page as the
  ones in the circle.
- 1 is the Colville Head Start row.

### Links changed

- **Peninsula Community Health Services: all 25 Kitsap and Mason family planning rows.** These rows linked to the
  DOH clinic finder. PCHS's own locations page, read in Chrome, shows each site's address and the call center number,
  (360) 377-3776. Our fetcher can't read that page, but robots.txt allows access.
  - **Address fixed:** Fairview Middle School's health center is at 8107 Central Valley Rd NE. The list had 8017.
- **Public Health Seattle & King County: Auburn, Eastgate, Federal Way and Kent East Hill public health centers.**
  These rows linked to the DOH clinic finder. Each now links to its center page on kingcounty.gov, which shows the
  address and phone.
- **Compass Day Center:** now links to Compass Housing Alliance's own page for the center.
- **17 rows whose link was a homepage** now link to the page with the site's address and phone. Examples: Lahai
  Health's medical clinic, Renewal Food Bank, Sunrise Outreach Center's food pantries, ReWA, TRAC Associates ×3, Hearing
  Speech & Deaf Center, People For People employment, and naloxone sites at YouthCare, Intercept, Safe Streets,
  Riverside Fire and Rainier Valley Food Bank.

### Not confirmed in the circle, and why

Nothing here shows a site is closed. These rows stay as they are.
- **No organization website found (21 rows):**
  - 13 family planning rows from the DOH clinic finder with no organization named. Most look like Planned Parenthood
    health centers: their pages aren't in Planned Parenthood's sitemap and its state listing can't be read.
  - Naloxone-finder sites with no site we could find: Exodus Bridge for Empowerment, New Era Mental Health, Engage
    Health Federal Way.
  - Center for Independence (Lakewood) and Alliance of People with disAbilities, both listed in the WCLC directory.
- **Site found, address not on it:**
  - YWCA employment (BFET) sites ×6 and its Denny Building site: the YWCA locations page draws its list on a map.
  - College BFET campuses (Bates ×2, Green River, Pierce, Olympic, Yakima Valley): the BFET pages don't give the
    campus address.
  - Three Seattle school-based health centers (Cleveland, Ingraham, Rainier Beach) aren't on Public Health's center
    pages.
  - NAMI Seattle, Open Doors for Multicultural Families, Northwest Access Fund, Horn of Africa Services, Safe Haven
    (Toppenish), ANEW, WorkSource Union Gap.
- **Robert Clewis Center ×2:** Public Health's syringe services pages weren't found in the county sitemap.
- **Recovery Cafe SODO:** the address is on recoverycafe.org, but the row has no phone and the site has no general
  mailbox.

## Colville Head Start (2 rows that round 28 skipped)

| Row | Result |
|---|---|
| Rural Resources, Colville Center A & B, 347 E Astor Ave | **Confirmed.** Rural Resources' own Early Childhood Classrooms page lists "E. 347 Astor", and the site has info@ruralresources.org. Linked. The row's phone isn't on the site. |
| EWU Colville Early Head Start, 985 S Elm St | **Not confirmed.** EWU's Early Head Start site gives a toll-free number, (800) 776-9136, but no Colville site or address. The row stays unlinked. |

## Checks

- Services tests: 89 OK. Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark: no top-3 changes.
- Build: 3,746 rows, all audit overrides applied (none missing), 973 links set in total.

## Limits

- The address match checks the street number and the first street word. Belfair's "State Rt 300" was matched to
  "State Route 300" by eye.
- Sites that draw their location lists with script, such as YWCA, can't be checked this way.
