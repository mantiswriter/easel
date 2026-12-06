# Round 27 quality audit (2026-12-06)

This round is quality only: no new rows or programs. It covered four things:

1. The 10 tribal rows that the tribes' own pages don't confirm. Isaac decided to remove them.
2. The Suquamish WIC address.
3. A new link for SAGE in Wenatchee.
4. The own-site check for six more sources: Seattle food committee, WSDA food leads, LIHEAP agencies, DV programs,
   community action agencies and the non-tribal DOH WIC clinics.

The rules are the same as rounds 24 to 26:
- **Address passes** if the organization's own page shows the street number and street name.
- **Contact passes** if the page shows the row's phone, or an organization mailbox is on the organization's site.
- Rows that aren't found are **not confirmed**. They are not removed unless the organization's own page says the site
  closed, or Isaac decides.

Fixes are in `curated/audit_overrides.csv`.

## 1. Tribal rows removed (Isaac's decision)

Rounds 25 and 26 checked each of these on the tribe's own public page and could not confirm them. Under the tribal
rule (PR 73), a tribal program is a row only when the tribe's own page lists it. Isaac chose to remove them (decision
relayed by the coordinator). Each is logged in REJECTED in `sources/__init__.py`.

| Row | Why not confirmed |
|---|---|
| Makah Tribe-Neah Bay WIC | makah.com doesn't name WIC, the address or the phone |
| Quinault Indian Nation WIC: Queets, Taholah, Aberdeen (3) | WIC is named as a service, but no site address or WIC phone |
| Lummi Tribal Health Center (First Steps MSS) | No First Steps or maternity support mention on the tribe's sites |
| Yakama Nation-White Swan WIC | The tribe's WIC page lists only the Toppenish office |
| Quileute Tribe Health Center-Hoh River WIC | The list gives the La Push address for it; no Hoh River site on the tribe's page |
| SPIPA-Nisqually-Olympia WIC | The list's phone (426-3224) isn't on SPIPA's WIC page |
| SPIPA-Shoalwater Bay-Tokeland WIC | Neither the address nor the phone is on SPIPA's WIC page |
| Lower Elwha Klallam Tribe-Port Angeles WIC | No WIC mention on elwha.org or elwhahealth.org (98 pages read) |

The 18 confirmed tribal WIC rows stay, with the links and phones set in rounds 25 and 26.

## 2. Suquamish WIC address

The tribe's own WIC page (suquamish.nsn.us/health-division/wic/) gives 19950 Seventh Ave NE, Poulsbo. The state
list had 18490 Suquamish Way NE, Suquamish. Tribal rows follow the tribe's page, so the row now uses the tribe's
address, city and zip.

`set_address` can now take `"street | city | zip"` to move a row to another town. It then clears the old
coordinates rather than keeping a point in the wrong town. A test covers this.

## 3. SAGE, Wenatchee

The old link, findsafety.org, returns 404. The organization is now Sage Advocacy Center. Its own site,
https://www.sageadvocacycenter.org/, gives 710 N. Chelan Ave and (509) 663-7446. The coordinated entry row now links
there. The DV row for SAGE already did.

## 4. Own-site check

Every row in these sources was checked, not a sample. The check started at the row's own link, or at the
organization's site when the row linked to a state list (DOH WIC, the CAA directory), and looked through that site's
location and contact pages. YVFWC and CBHA were read in Chrome: they block our fetcher, but their robots.txt allows
access.

| Source | Rows | No own site | Unreachable | Checked | Address found | Phone found | Org email on site | Contact (phone or email) | Links changed |
|---|---|---|---|---|---|---|---|---|---|
| doh_wic_clinics (non-tribal) | 180 | 12 | 0 | 168 | 110/166 (66%) | 105/168 (63%) | 75/168 | 122/168 (73%) | 95 |
| wscap_caa | 29 | 1 | 0 | 28 | no address in rows | 21/28 (75%) | 13/28 | 23/28 (82%) | 21 |
| commerce_liheap | 30 | 0 | 0 | 30 | 20/23 (87%) | 27/30 (90%) | 14/30 | 28/30 (93%) | 4 |
| wsda_efap_leads | 24 | 0 | 0 | 24 | 16/17 (94%) | 21/24 (88%) | 16/24 | 22/24 (92%) | 1 |
| dshs_dv_programs | 64 | 0 | 4 | 60 | no address in rows | 49/60 (82%) | 37/60 | 55/60 (92%) | 0 |
| seattle_food_committee | 29 | 0 | 1 | 28 | 24/27 (89%) | 22/27 (81%) | 14/28 | 27/28 (96%) | 5 |

A link was changed only when the new page is on the organization's own site and shows the address (or the row has
no address) and the contact. Most LIHEAP, food and DV rows already linked to their own page, so few links changed.
DV rows have no address by design (no shelter addresses).

**No own site found:**
- WIC: Asotin, Garfield and Lincoln county health; Pacific County (Long Beach, South Bend); Skamania County (its site
  returns 403); Pregnancy Aid of Snohomish County (6 sites).
- CAA: Clark County Department of Community Services.

**Unreachable:** DV Center of Grays Harbor, CIELO Project (Olympia, Shelton), DOVE House (its robots.txt disallows
our fetcher), St. Vincent de Paul Food Bank.

**WIC misses, and why.** Most are organizations whose sites describe WIC but don't list each WIC site's address or
number: Public Health Seattle-King County (5), Family Health Centers (6), Virginia Mason Franciscan (4) and Lewis
County (4). MultiCare's WIC location pages confirmed most of its sites' addresses, but only 3 of its WIC phones.
These rows are not confirmed, but nothing shows they are closed.

## Checks

- Services tests: 88 OK. Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3: no top-3 changes. Four personas' exclusion notes count one fewer WIC site.
- Unite Us benchmark: no top-3 changes.
- Build: 3,752 rows; audit overrides all applied (none missing); 37 removed in total, 576 links set.

## Limits

- Org mailboxes are counted per organization, not per site.
- The address match checks the street number and the first street word.
- "Not found" means the site doesn't list it. It does not mean the site is closed.
