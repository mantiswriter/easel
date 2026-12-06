# Round 26 quality audit (2026-12-06)

This round is quality only: no new rows or programs. It covered three things:

1. Two tribal WIC phone switches.
2. A check of every other tribal row on the tribe's own public page, following PR 73's rule.
3. The own-site check for three more sources: curated rows with no evidence claims, coordinated entry, and SAMHSA.

The rules are the same as rounds 24 and 25:
- **Address passes** if the organization's own page shows the street number and street name.
- **Contact passes** if the page shows the row's phone, or an organization mailbox is on the organization's site.
- Rows that aren't found are **not confirmed**. They are not removed unless the organization's own page says the site
  closed.

Fixes are in `curated/audit_overrides.csv`.

## 1. Phones switched (Isaac's decision)

| Row | Old phone (state list) | New phone (tribe's own page) |
|---|---|---|
| Yakama Nation-Toppenish WIC | (509) 865-1713 | (509) 865-2102 x0353 |
| Quileute Tribe Health Center-La Push WIC | (360) 374-3349 | (360) 374-9035 |

## 2. Tribal rows checked on the tribe's own page

"WIC" means the page names the WIC program. Address and phone are the row's values as found on the tribe's site. A
row gets the tribe's page as its link when that page confirms it.

| Row | Tribe's page | WIC | Address | Phone | Outcome |
|---|---|---|---|---|---|
| Colville WIC: Grand Coulee, Inchelium, Keller, Nespelem, Omak (5) | cct-hhs.com/wic | yes | not on page | see note | **Confirmed (program).** The service area names all 5 towns. Linked. |
| Colville HRSA: Inchelium Community Health Center | colvilletribes.com/social-services | – | yes | no | Partly confirmed. Linked. |
| Colville HRSA: San Poil Valley Community Health | colvilletribes.com/contact-us | – | no | yes | Partly confirmed. Linked. |
| Lummi Nation Health Center WIC | lummihealth.gov WIC page (Chrome) | yes | not on page | see note | **Confirmed (program).** Linked. |
| Lummi Tribal Health Center (First Steps MSS) | lummihealth.gov, lummi-nsn.gov | – | – | – | **Not confirmed**: no First Steps, MSS or maternity support mention found. |
| Makah Tribe-Neah Bay WIC | makah.com (Chrome) | no | no | no | **Not confirmed.** |
| Nooksack Health Center WIC | nooksacktribe.org/health/medical-clinic/ | yes | yes | yes | **Confirmed.** Linked. |
| Port Gamble S'Klallam WIC | pgst.nsn.us/wic/ | yes | yes | see note | **Confirmed.** Linked. |
| Puyallup Tribal Takopid Health Center WIC | puyalluptribalhealthauthority.com WIC page | yes | yes | yes | **Confirmed.** Linked. |
| Quinault Indian Nation WIC: Queets, Taholah, Aberdeen (3) | quinaultindiannation.com | WIC named as a service | no | no | **Not confirmed**: no site addresses or WIC phone. |
| Suquamish Tribe WIC | suquamish.nsn.us/health-division/wic/ | yes | **different** | yes | Confirmed program and phone. Linked. The page gives 19950 Seventh Ave NE, Poulsbo, but the row has 18490 Suquamish Way NE. Reported, not changed. |
| Spokane Tribe WIC | spokanetribe.com social services page | yes | yes | yes | **Confirmed.** Linked. |
| Swinomish WIC | swinomish-nsn.gov WIC page (Chrome) | yes | yes | see note | **Confirmed.** Linked. |
| Tulalip Health Clinic WIC | tulaliphealthsystem.com/CommunityHealth/WIC | yes | yes | yes | **Confirmed.** Linked. |

**Phones changed on these rows:**
- **Colville WIC (5 rows):** the list's number was a named staff member's cell on the tribe's page. Changed to the
  program line, (509) 634-2979.
- **Port Gamble S'Klallam:** the list's number was a named home visitor's office line. Changed to the page's main
  number, (360) 297-2646.
- **Lummi WIC:** changed to the WIC number on the tribe's site, 360-380-6922.
- **Swinomish:** changed to the WIC office number on its page, (360) 466-7269.

**Who is served** (quoted from the tribes' pages as `eligibility_requirements` claims):
- **Colville WIC:** non-members are served. The page says you do not need to be a tribal member.
- **Lummi WIC:** serves members of a federally recognized tribe, and non-tribal mothers of tribal children during
  pregnancy and postpartum.
- **Others:** the Tulalip, Swinomish and Puyallup pages describe the usual WIC eligibility and don't limit it to
  members.

**Rows for Isaac to decide on.** None were removed.
- Not confirmed: Lummi MSS, Makah WIC, Quinault WIC (3).
- Address differs: Suquamish WIC.
- From round 25, still not confirmed: Yakama White Swan, Quileute Hoh River, SPIPA Nisqually, SPIPA Shoalwater Bay,
  Lower Elwha.

## 3. Own-site check: curated rows without evidence, coordinated entry, SAMHSA

Every row in these groups was checked, not a sample. Each check started at the row's own link and looked through
that site's location and contact pages.

| Group | Rows | No own link | Unreachable | Checked | Address found | Phone found | Org email on site | Contact (phone or email) | Links changed |
|---|---|---|---|---|---|---|---|---|---|
| commerce_coordinated_entry | 90 | 13 | 4 | 73 | 47/70 (67%) | 48/71 (68%) | 35/73 | 61/73 (84%) | 8 |
| samhsa_findtreatment | 84 | 11 | 4 | 69 | 56/68 (82%) | 40/69 (58%) | 12/69 | 47/69 (68%) | 12 |
| curated, no evidence claims | 56 | 0 | 1 | 55 | 45/47 (96%) | 52/53 (98%) | 13/55 | 54/55 (98%) | 10 |

**Curated rows:** 35 of the 56 come from the state's Community Living Connections directory, which is their official
source. Their links were left as they are.

**Why rows didn't match:**
- **Coordinated entry misses** are mostly agencies whose sites give one central intake number rather than each office's
  address, for example Coastal Community Action (4 offices) and Volunteers of America. A few rows list "n/a" or
  "multiple access points" as their address.
- **SAMHSA phone misses** are mostly intake lines with an extension, or a PO Box used as the address (Triumph, New
  Horizon). These are not confirmed, but nothing suggests they are closed.

**Unreachable rows:**
- Multicultural Child and Family Hope Center (2 rows) and Dove House: their robots.txt disallows our fetcher, so they
  were not read.
- SAGE: its link, findsafety.org, returns 404. The organization itself is still listed widely. A new link is needed,
  left for later.
- Kaiser Permanente (2 rows): the site loops on redirects.

**Removed (1 row), with the reason in REJECTED:**
- **Recovery Center at EvergreenHealth Monroe** (SAMHSA). EvergreenHealth's own page, read in Chrome, says it has
  closed Recovery Center operations at that facility and ended its detox and residential programs. Only a virtual
  outpatient program remains.

**Confirmed in Chrome:**
- CONQUER Clinics, Oak Harbor: address and phone. Linked to its own page.

## Checks

- Services tests: 87 OK. Places tests: 17 OK. Demo tests: 23 OK.
- All 306 edge-case profiles pass.
- Run 3 and the Unite Us benchmark are unchanged.

## Limits

- Org mailboxes are counted per organization, not per site.
- The address match checks the street number and the first street word.
- "Not found" means the site doesn't list it. It does not mean the site is closed.
