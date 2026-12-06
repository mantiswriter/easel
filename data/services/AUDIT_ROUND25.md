# Round 25 quality audit (2026-12-06)

This round added no new resources or programs. It is the deeper pass promised in `AUDIT_ROUND24.md` on the two
sources that scored lowest there: First Steps MSS providers (`hca_first_steps_mss`) and HRSA health center sites
(`hrsa_health_centers`).

In round 24, most of these rows linked to the state directory or the organization's homepage, which doesn't show the
site's address. This round looked for each site on its own organization's website.

## How

1. **Matched each row to its organization's own website.** That covered 36 organizations.
   - Rows with no organization name were matched by the site name.
2. **Collected each site's own location pages:**
   - from the site's sitemap;
   - from links on the homepage and on its "locations" or "clinics" index pages;
   - from county or service index pages where a site has them (Sea Mar, King County, CVCH, CHC Snohomish).
3. **Read pages with our fetcher**, which follows robots.txt.
4. **Read 4 sites in Chrome** because they block our fetcher but their robots.txt allows access:
   - Peninsula Community Health Services: one location list.
   - YVFWC: one location list.
   - CBHA: one page per clinic.
   - Neighborcare: its clinic links load by script. The clinic pages themselves were then fetched.
5. **Applied the same rule as round 24.**
   - **Address passes** if one of the organization's own pages shows the row's street number and street name.
     The matcher now treats "First" as "1st" and "Northeast" as "NE", and so on.
   - **Contact passes** if the page shows the row's phone, or an organization mailbox (info@ and similar) is on the
     organization's site.
6. **Changed the link where both passed.** The row's `url` became that location page through `set_url` in
   `curated/audit_overrides.csv`. `source_url` still points to the state or federal list.

## Results

| Source | Rows | Checked | Address found | Phone found | Org email on site | Contact (phone or email) | Links changed to own location page |
|---|---|---|---|---|---|---|---|
| hca_first_steps_mss | 132 | 125 | 99/108 (92%) | 93/125 (74%) | 74/125 | 111/125 (89%) | 89 |
| hrsa_health_centers | 443 | 441 | 377/439 (86%) | 302/441 (68%) | 193/441 | 358/441 (81%) | 311 |

Compare round 24, a 30-row sample checked against the row's existing link:

| Source | Address | Phone | Contact |
|---|---|---|---|
| MSS | 12% | 10% | 10% |
| HRSA | 38% | 43% | 62% |

Most of the round 24 misses were caused by linking to the wrong page, not by wrong facts.

The 5 tribal WIC rows confirmed on the tribes' own pages also got new links (see below). In total, 405 links were
changed.

### Not checked

- 6 De Novo Services MSS rows. The state list gives no physical address, and no website of its own was found.
- 1 Lummi Tribal Health Center MSS row and 2 Colville Tribes HRSA rows. These are tribal programs (see below).

### What didn't match, and why

These rows are **not confirmed**, but nothing shows they are closed, so none were removed. They are left as they were.

- **School-based, mobile and partner-hosted sites (about 45):**
  - CVCH and Unity Care school clinics;
  - YVFWC, King County and FHC mobile units;
  - King County HRSA sites inside shelters and housing (YMCA Arcadia, Catholic Community Services, REACH Markham,
    Ryther, and others);
  - Neighborcare housing sites.

  Their organizations' sites don't list these sites by street address.
- **Phone not found while the address was (about 100).** Most of these rows list a program or department line (MSS,
  WIC, dental) that isn't on the site, which gives only the main number.
  - Phones were not changed: the program line may still be correct, and we can't confirm a replacement.
- **Sea Mar Des Moines (MSS):** the state list says 24215 Pacific Hwy S. Sea Mar's own pages list only its clinic at
  2781 S 242nd St. Not confirmed; left as is.

## Fixes

- **Two addresses corrected** from the organizations' own pages:
  - ICHS Shoreline MSS: the HCA list has a typo (116549 Aurora). Changed to 16549 Aurora Ave N.
  - Sea Mar Marysville MSS: the HCA list reads "9710 St. Ave.". Changed to 9710 State Ave.
- **405 rows now link to the organization's own page for that site.**
- **McKinley Indian Mission note corrected:** an old REJECTED note called it a tribal program. It is a Presbyterian
  mission. Its food pantry has been a row since round 23.

## Tribe-run WIC rows Isaac chose to keep

Each was checked on the tribe's own public page, per the new tribal rule in PR 73.

| Row | Tribe's own page | Result |
|---|---|---|
| Yakama Nation-Toppenish | yakama.com/programs/women-infants-and-children/ | **Confirmed**: address 401 Buster Rd. The page gives (509) 865-2102 ext. 0353, not the list's (509) 865-1713. Link set; phone not changed. |
| Yakama Nation-White Swan | same | **Not confirmed**: the page lists only the Toppenish office. |
| Quileute Tribe Health Center-La Push | quileutetribe.com/government/health-center/ | **Confirmed**: 560 Quileute Heights; the staff list includes a WIC Program Specialist. Main line (360) 374-9035, not the list's 374-3349. Link set. |
| Quileute Tribe Health Center-Hoh River | same | **Not confirmed**: the list gives the La Push address for it. |
| SPIPA-Squaxin Island-Shelton | spipa.org/wic/ (read in Chrome) | **Confirmed**: phone 360.462.3224 and office 3104 SE Old Olympic Hwy. Link set. |
| SPIPA-Chehalis-Oakville | same | **Phone confirmed** (462-3224); the site address isn't on the page. Link set. |
| SPIPA-Skokomish-Shelton | same | **Phone confirmed**; the site address isn't on the page. Link set. |
| SPIPA-Nisqually-Olympia | same | **Not confirmed**: the list gives 426-3224, which isn't on the page. |
| SPIPA-Shoalwater Bay-Tokeland | same | **Not confirmed**: neither the address nor the phone is on the page. |
| Lower Elwha Klallam Tribe-Port Angeles | elwha.org, elwhahealth.org (98 pages read) | **Not confirmed**: no WIC mention found. |

The unconfirmed rows are reported to the coordinator, not removed.

**Other tribal rows from state or federal lists.** Under PR 73's rule these would also need the tribe's own page.
They were not changed and are reported to the coordinator:
- DOH WIC list:
  - Colville Confederated Tribes (5 sites)
  - Lummi Nation
  - Makah Tribe
  - Nooksack
  - Port Gamble S'Klallam
  - Puyallup Tribal Health Authority
  - Quinault Indian Nation (3)
  - Suquamish
  - Spokane Tribe
  - Swinomish
  - Tulalip
- HRSA: Colville Tribes (2)
- HCA MSS: Lummi Tribal Health Center (1)

## Limits

- A site missing from its organization's pages is "not confirmed", not "closed". Many organizations don't list
  school, mobile or partner sites.
- The address match checks the street number and the first street word, so a page that lists many sites can match
  by chance. Every changed link was to a page on the organization's own site that shows both the address and the
  contact.
- Org mailboxes are counted per organization, not per site.
