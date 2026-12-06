# Round 32 quality audit (2026-12-06)

This round is quality only: no new rows or programs. It covers three things:
1. The other 874 curated rows with evidence claims, checked on each organization's own site. Round 31 did the 347
   rows near 98118, 98003 and 98948.
2. Isaac's follow-ups in Chrome for pages our fetcher can't read: Planned Parenthood, YWCA, the college employment
   (BFET) campuses, and the rows earlier rounds couldn't reach.
3. An update to `AUDIT_SUMMARY.md`.

The rules are the same as rounds 24 to 31:
- **Address confirmed:** the organization's own page shows the street number and street name.
- **Contact confirmed:** the page shows the row's phone, or the site has a general organization mailbox.
- **A link changes only when the row linked to a list page, a Facebook page or a bare homepage.** The new page must
  show the address (or the row has none) and the contact.
- **Removed:** only when the organization's own page says the site closed. No page said so this round.
- **Chrome:** used only where robots.txt allows access. Each fix made from a page read in Chrome says so in its reason.
  Sites that bar all crawlers in robots.txt were left alone:
  - Samish (rounds 28 to 30);
  - Yakima Valley College, new this round.

Fixes are in `curated/audit_overrides.csv`.

## 1. The other 874 curated rows with evidence claims

| Rows | Org site found | Checked | Address confirmed | Phone confirmed | Contact confirmed | Links changed |
|---|---|---|---|---|---|---|
| 874 | 777 | 776 | 384/486 (79%) | 494/586 (84%) | 542/776 (70%) | 25 by the fetcher, plus the Chrome fixes below |

**For all 1,221 rows (rounds 31 and 32 together), before the Chrome fixes:**
- 1,102 checked;
- address confirmed for 663/793 (84%);
- contact confirmed for 788/1,102 (72%).

**The 25 fetcher links:**
- OIC of Washington's locations page.
- Northwest Justice Project's get-legal-help page.
- The contact pages of the Center for Workforce Development and Recovery, Next Success and TRAC Associates (×2).
- Community action agencies whose row linked to the Commerce weatherization or energy list: Community Action
  Partnership, HopeSource, CAC of Lewis, Mason & Thurston, Benton-Franklin CAC, Chelan-Douglas CAC, OlyCAP, Coastal
  Community Action Program, Okanogan County CAC and CAC of Whitman County.
- Weatherization pages of Snohomish County and the Seattle Office of Housing.
- Opportunity Council's service-area page.
- Jefferson County Public Health ×4: the Quilcene and main clinics, and the Port Townsend and Chimacum school-based
  health clinics.
- NEW Health's locations page for its Newport and Colville family planning rows.
- Rural Resources' venue page for the South Ferry County pop-up food pantry in Inchelium.

## 2. Chrome follow-ups

| Group | Rows | Result |
|---|---|---|
| **Planned Parenthood health centers** (family planning, from the DOH clinic finder) | 29 | **All 29 addresses confirmed**, each on its own health center page on plannedparenthood.org. All 29 now link to that page. **7 phones changed** to the center's number on that page, because the list's number isn't on it: Pasco, Moses Lake, Ellensburg and Kennewick now use (866) 904-7721, and Friday Harbor, Mount Vernon and Bellingham now use (877) 714-1149. This includes the 13 rows round 31 couldn't match. |
| **YWCA Seattle King Snohomish employment (BFET) sites, and its Denny Building naloxone site** | 8 | The locations page, read in Chrome, lists 24 sites with addresses. **Greenbridge and Family Village Redmond** are confirmed (address and phone) and now link to their location pages. Opportunity Place, Riverton (Tukwila), Auburn and the Denny Building: address confirmed, but the list's phone isn't on the site and it shows no general mailbox, so they're unchanged. **Lynnwood: address withheld.** The site lists 6027 208th St SW as Pathways Emergency Shelter, and we don't publish shelter addresses. WorkSource Rainier isn't a YWCA location. |
| **Bates Technical College BFET** | 3 | All 3 campus addresses confirmed on the BFET page. **Phones changed** to (253) 680-7000, the number the page lists for each campus. The Downtown row had a named staff member's line, and the other two numbers aren't on the page. |
| **Olympic College BFET** | 3 | Bremerton address confirmed (Poulsbo and Shelton aren't shown). **Phones changed** to the program's contact line, (360) 475-7186. Shelton's number was a named staff member's line, and Bremerton and Poulsbo's isn't on the page. |
| **Pierce College BFET** | 2 | Both campus addresses confirmed. Fort Steilacoom's phone is on the page. **Puyallup's phone changed** to (253) 964-6265, the program number the page gives for questions. |
| **Green River College BFET** | 4 | The old BFET page now redirects to a general academics page. The Workforce Education contact page shows (253) 931-6550, which confirms the phone for 3 rows, but no campus street addresses. Unchanged. |
| **Yakima Valley College BFET** | 1 | Not checked: yvcc.edu's robots.txt bars all crawlers except a few named search engines. |
| **Skagit Regional Health** (rural health clinics) | 2 | Darrington Family Medicine and Camano Island are confirmed (address and phone) and now link to their location pages. |
| **Sunnyside Community Hospital, now Astria Health** (rural health clinics) | 7 | Astria's locations page shows all 7 clinics' addresses and phones. All 7 now link to it. |
| **NorthEast Washington ESD 101 ECEAP** | 18 | newesd.org is now a parked domain, and the ESD's site is esd101.net. Its ECEAP page (Locations tab) shows 13 of the 18 sites' addresses. 8 of those rows are also confirmed by phone and now link there. Four of these use the ECEAP enrollment line, (509) 323-2720, which the page gives for enrollment questions. The other 5 show a different site number from the list, and 5 rows' addresses aren't on the page, so those 10 are unchanged. |
| **ESD 123 ECEAP** | 16 | Its ECEAP page shows the program line, (509) 544-5704, used by all 16 rows, but no site addresses. Unchanged. |
| **Domestic Violence Center of Grays Harbor** | 2 | The center's own site shows 2306 Sumner Ave and its 24/7 line, (360) 538-0733. That confirms the coordinated entry row. The DSHS DV row linked to a Facebook page and had a toll-free number that isn't on the site. It now links to dvcentergh.org and uses the 24/7 line. |
| **CIELO** (Olympia, Shelton; sexual assault program) | 3 | **cieloprograms.org now redirects to an unrelated foreign site.** The AOC row's link to it was removed, using a new `clear_url` action (with a test). The two DSHS rows link to CIELO's Facebook page and are unchanged. Nothing shows CIELO closed, so all 3 rows stay. |
| **St. Vincent de Paul Food Bank** (Seattle) | 1 | **Confirmed.** Its food bank page shows 5972 Fourth Avenue South, and the site has info@svdpseattle.org. It already links there. |

## Still not confirmed, and why

Nothing here shows a site is closed. These rows stay as they are.
- **NEW Health:** it lists one central number, (509) 935-6004, for every site. The five HRSA rows with old clinic numbers
  (Springdale, Chewelah, Selkirk, Lake Spokane, Loon Lake) belong to the HRSA source, not this round's curated rows.
  They are left for a later round.
- **DDA offices:** the address is on DSHS's office-locations page, but neither the row's phone nor a general mailbox is.
- **BrightSpark Kaleidoscope:** address confirmed; the rows have no phone.
- **Small food pantries** from the Google Docs and Coastal Harvest lists: no sites of their own.
- **Family planning rows not run by Planned Parenthood:**
  - Yakima Clinic, Tacoma Clinic (1401-A MLK) and Pasco Clinic (6115 Burden);
  - CBHA Royal City and Othello;
  - White Salmon and Goldendale;
  - Family Health Centers Tonasket, Twisp and Brewster;
  - the Pearsall Building in Aberdeen.
  
  These clinics either have no own page for the site or don't show the row's phone.
- **EWU Colville Early Head Start** (from round 31): EWU's site gives no Colville address.

## Checks

- Services tests: 90 OK (one new, for `clear_url`). Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark: no top-3 changes.
- Build: 3,746 rows, all audit overrides applied (none missing). 1,047 links set in total. 42 phones fixed. 25
  addresses withheld. 1 link cleared.

## Limits

- The address match checks the street number and the first street word.
- Chrome pages were read once. Sites that draw lists by script (YWCA, ESD 101's tabs, Astria) can change their
  layout.
- Where a page gives one program line for several campuses (Bates, Olympic), every campus row now uses that line.
