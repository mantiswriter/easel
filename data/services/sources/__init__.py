"""Source registry. Add a new source module here (order = build order)."""

ORDER = [
    "hrsa_health_centers",
    "samhsa_findtreatment",
    "headstart_locator",
    "doh_wic_clinics",
    "dcyf_eceap",
    "nppes_perinatal",
    "commerce_coordinated_entry",
    "hca_nemt_brokers",
    "hca_first_steps_mss",
    "dcyf_strengthening_families",
    "doh_cyshcn",
    "wsda_efap_leads",
    "wscap_caa",
    "dshs_dv_programs",
    "aoc_csap",
    "cms_rhc",
    "planned_parenthood_wa",
    "seattle_food_committee",
    "commerce_liheap",
    "dshs_cso",
    "statewide_lines",
    "curated",
]

# Sources we checked and did NOT use. Keep this list so nobody re-adds them by accident.
REJECTED = [
    {"name": "DCYF licensed child care centers (data.wa.gov was8-3ni8)", "url": "https://data.wa.gov/d/was8-3ni8",
     "reason": "Team decision 2026-12-05: private licensed centers (e.g. franchise preschools) are businesses, not "
               "resources. Child care rows are only free or public programs: Head Start, Early Head Start, ECEAP, "
               "subsidy help and referral lines. 1,889 of 1,892 centers carry a state payment number, so the file "
               "cannot tell which take the subsidy. Removed with all 1,892 rows."},
    {"name": "Washington 211 resource directory", "url": "https://wa211.org",
     "reason": "Terms prohibit scraping, reuse and redistribution. Linking users to wa211.org is fine."},
    {"name": "WA DOH Public Health Programs and Resources Search (pprs.doh.wa.gov)", "url": "https://pprs.doh.wa.gov/legal/terms-of-use",
     "reason": "Directory data is licensed from Washington 211; terms forbid scrapers, bulk copying and "
               "republishing without a signed agreement with WA 211. Link out only."},
    {"name": "WSDA Farm to Food Pantry sub-agency list", "url": "https://agr.wa.gov/services/food-access/programs-and-services/farm-to-food-pantry-(f2fp)-initiative/sub-agency",
     "reason": "Official and current (2026-10-27) but it is a grant-funds table: agency names and counties, no addresses "
               "or phones. Not a pantry directory. No official open food-pantry location list found yet."},
    {"name": "Nurse-Family Partnership WA sites", "url": "https://www.nursefamilypartnership.org/",
     "reason": "No open site list found; state profile PDFs are summaries. Pending: ask DCYF home visiting for a site list."},
    {"name": "National Diaper Bank Network member map", "url": "https://nationaldiaperbanknetwork.org/",
     "reason": "Not checked in time; reuse terms unknown. Pending."},
    {"name": "Northwest Harvest Food Access Network map (329 sites)", "url": "https://www.northwestharvest.org/legal/",
     "reason": "Terms forbid systematic or automated data collection, scraping and republishing. Link out only."},
    {"name": "Food Lifeline 'find food' page", "url": "https://foodlifeline.org/free-food-resources",
     "reason": "Not a dataset: it links out to Seattle Food Committee (used), the community fridge map (used) and others."},
    {"name": "City of Seattle food banks and meal sites PDF", "url": "https://www.seattle.gov/documents/departments/humanservices/foodbanksmealsites.pdf",
     "reason": "Returns 404 (checked 2026-12-04). data.seattle.gov has no food bank dataset."},
    {"name": "Seattle Public Schools 'Food for All' guide (Nov 2025)", "url": "https://www.seattleschools.org/wp-content/uploads/2025/10/Seattle-Food-Resources.pdf",
     "reason": "Official and recent, but a compiled PDF guide of other groups' sites. Used only to confirm that "
               "curated mutual aid rows are still active; rows cite each group's own page."},
    {"name": "Instagram-only Seattle mutual aid groups (Super Familia, A Will & A Way, For The People 206, "
             "Homies Helping Homies, Shuttsie Love, Stop the Sweeps)", "url": "https://southseattleemerald.org/community/south-end-guides-mutual-aid-groups-in-seattle",
     "reason": "No site of their own to verify currency, and contacts are personal Gmail or DM accounts. Not listed; "
               "a navigator can find them from the South Seattle Emerald guide."},
    {"name": "(North) Beacon Hill Mutual Aid", "url": "https://sites.google.com/view/beaconhillma",
     "reason": "Re-read 2026-12-05: the page still describes COVID-19-era work ('this COVID-19 crisis') with no date or "
               "season. It lists clothes, tents, propane refills and food (via a weekly Rainier Valley Food Bank "
               "partnership) for unhoused neighbors in North Beacon Hill and Saturday-morning outreach, but gives no "
               "place, distribution time or way to ask for help except Instagram and email. The North Beacon Hill "
               "community fridge is listed instead."},
    {"name": "Crisis Connections 'Emergency Services Brochure: Seattle Food Resources' (quarterly PDF, by weekday)",
     "url": "https://crisisconnections.org/wp-content/uploads/2026/04/ESB-Seattle-Food-Services_Q2_2026_DESKTOP-PRINT.pdf",
     "reason": "Current (Q2 2026) and useful, but Crisis Connections runs King County 2-1-1 and the brochure gives no "
               "source or reuse terms, so it may be 211-derived. Link out for navigators; do not import."},
    {"name": "OIC of Washington diaper bank (Henry Beauchamp Community Center, Yakima)", "url": "https://www.oicofwa.org/",
     "reason": "Listed in 211 and directory sites, but oicofwa.org itself does not describe a diaper bank, its hours or rules "
               "(checked 2026-12-04). OIC's own food bank page is used instead. Add when OIC's site lists it."},
    {"name": "OIC 'Food Banks in the Yakima and Lower Valley' flyer (PDF)", "url": "https://www.oicofwa.org/programs/support/nutrition/",
     "reason": "Pending lead: OIC supplies these pantries and links the flyer from its nutrition page. Not imported; each "
               "pantry should be checked on its own site (most small pantries have none)."},
    {"name": "Triumph Treatment Services (Yakima) diaper bank", "url": "https://triumphtx.org/",
     "reason": "Only directories list a Triumph diaper bank; triumphtx.org mentions diapers only as a donation need. Not listed."},
    {"name": "Camp Hope / Transform Yakima Together; Sunrise Outreach Center; Northwest Community Action Center", "url": "",
     "reason": "No official site reachable under the names tried (2026-12-04); facts only from 211 and directories. Pending."},
    {"name": "Seattle food bank sites without usable details on their own pages", "url": "https://svdpseattle.org/get-help/food-bank/",
     "reason": "Evidence pass 2026-12-04: St. Vincent de Paul Seattle refused automated reads (HTTP 511); Blessed Sacrament "
               "outreach page 404; Salvation Army Greenwood loads hours by script; First AME and Cultivate South Park pages give "
               "no pantry details; SODO Community Market sits on northwestharvest.org, whose terms forbid automated collection "
               "(pages fetched by mistake were discarded unused). Rows kept; hidden characteristics left unknown."},
    {"name": "Emerald City Resource Guide (Real Change)", "url": "https://www.emeraldcityresourceguide.org/",
     "reason": "Current (8th ed., June 2026) and useful, but no reuse terms or export, and Real Change has said King "
               "County 2-1-1 helped identify its listings, so bulk import could carry 211 data. Link out; use it only to "
               "discover orgs, then add each from its own site. To import, ask Real Change for permission."},
    {"name": "Coverage pass 2026-12-05: orgs and pages not used", "url": "",
     "reason": "Languages: Sea Mar, Neighborcare (says 55+ languages but names none), CVCH (Spanish for behavioral health "
               "only) give no usable staff-language list on pages read; YVFWC and Peninsula CHS refused automated reads (HTTP "
               "403); Country Doctor timed out. Rows not added: Kandelia (school-based youth programs), Helping Link (classes, no "
               "family service details), Lavender Rights Project (intake closed, at capacity), Seattle Counseling Service and "
               "Somali Family Safety Task Force (site unreadable / not found), ukrainiancommunitycenter.org (a New Jersey org), "
               "Marshallese American Network (no official site found). Child care, Head Start and ECEAP hours not filled: "
               "findchildcarewa.org failed TLS verification and its provider pages load by script; dcyf.wa.gov has no per-site hours."},
    {"name": "Direct-match pass 2026-12-05: pages and orgs not used", "url": "",
     "reason": "Dari: no WA org page read states Dari-speaking staff except ReWA, whose page lists a Dari brochure and "
               "'over 65 languages' (too indirect to claim a staffed language; not added). IRC Seattle pages cover overseas "
               "Afghanistan work; World Relief Spokane's Afghan page is links only; LCSNW, JFS Seattle and Refugee Connections "
               "Spokane pages state no Dari service; rrowa.org did not resolve; Kandelia's Dari refers to students. "
               "Food banks: Benton/Franklin none added: tri-citiesfoodbanks.org failed TLS verification, BFCAC refers to food "
               "banks but runs none, and searches found only directories and 211 entries. Share Vancouver (meals and shelter, not "
               "a pantry) skipped. Nourish Pierce County hours are only in a PDF/script, so hours left blank. Marysville hours "
               "are in a column layout that does not read reliably, so left blank. Yakima County's list: Northwest Harvest "
               "(terms forbid automated collection), Yakama Nation (tribal: add only from the tribe's own page) and veterans-, "
               "student- and 60+-only programs not added. (Corrected round 25: McKinley Indian Mission was wrongly listed here as "
               "tribal; it is a Presbyterian mission, not a tribal program, and its pantry was added as a row in round 23 from the "
               "Yakima County food bank list.) Head Start / ECEAP hours: none filled; grantee pages (EOCF, Spokane "
               "Public Schools, Inspire Development Centers) give no per-site hours; the hours found online were on directories, "
               "211 and ccwa.doh.wa.gov (same record ids as WA 211), which are not used."},
    {"name": "Emerald City guide orgs added without a stated sector", "url": "https://ths-wa.org/substance-use-treatment/pregnant-parenting-program/",
     "reason": "THS Pregnant & Parenting Program, New Traditions, Consejo, New Beginnings, St. Stephen Housing and Northwest "
               "Justice Project (CLEAR line) were added from their own sites on 2026-12-05, but none of the pages read says "
               "who runs them, so sector is left blank."},
    {"name": "Emerald City guide orgs not added", "url": "https://www.emeraldcityresourceguide.org/",
     "reason": "Discovery pass 2026-12-04. Already in the data: Refugee Women's Alliance, Neighborhood House (Head Start sites), "
               "Odessa Brown WIC; Catholic Community Services family page lists no pregnancy/parenting program. Not for "
               "families: Hospitality House and Sophia Way (single adult women), Teen Feed (unaccompanied youth), You Grow Girl "
               "(youth 11-25). Closed or not yet open: Gifts of Hope (holiday window over), KCBA family law clinics (closed to "
               "applications until early 2027), Filipino Community Village 2 housing (being built). No direct intake: LIHI and "
               "Compass family housing (via Coordinated Entry or no intake info). Unreadable: The NW Network (robots.txt "
               "disallows), CISC and Tukwila Pantry (no readable text), UW Medicine maternity page (fetch failed)."},
    {"name": "PantryMap (UW research map of community fridges and micro-pantries)", "url": "https://www.pantrymap.org/map",
     "reason": "Official and current (UW researchers, KUOW May 2026), but no export, API or reuse terms, and many "
               "micro-pantries sit at private homes; it also lists a site on the Port Madison Reservation (tribal: add only from the tribe's own page). "
               "Link out for navigators. To import, ask the UW team for a data agreement and drop home-hosted sites."},
    {"name": "Little Free Pantries (thelittlefreepantries.org)", "url": "https://www.thelittlefreepantries.org",
     "reason": "Site says it is no longer actively maintained; many hosts are private homes. Not listed."},
    {"name": "City Fruit, Harvest Against Hunger, UW Farm, Tilth Alliance", "url": "https://www.cityfruit.org",
     "reason": "Nonprofit food-system groups that supply food banks, farmers or paid CSAs/farm stands; none lists a free "
               "direct service for families with a place and time. Not service locations."},
    {"name": "Mary's Place family shelter; Open Arms Perinatal Services", "url": "https://www.marysplacewa.org/",
     "reason": "Pending: both sites refused automated reads on 2026-12-04, so the facts could not be checked."},
    {"name": "WA Diaper Program 2026-2027 grantees (Commerce)", "url": "https://www.commerce.wa.gov/community-initiatives/wa-diaper-program/",
     "reason": "Pending: the Commerce page gives names and links only. Add each grantee from its own site; "
               "Port Gamble S'Klallam Tribe: add only from the tribe's own page."},
    {"name": "WA DOH Health Care Provider Credential Data (data.wa.gov qxh8-f4bd)", "url": "https://data.wa.gov/d/qxh8-f4bd",
     "reason": "Individual licensees (names, credential status), not service locations. Privacy risk, little value."},
    {"name": "Weatherization-only rows in Commerce's LIHEAP county table (King County Housing Authority, Seattle Office of "
             "Housing, Housing Authority of Skagit County)", "url": "https://www.commerce.wa.gov/community-opportunities/liheap/",
     "reason": "Checked 2026-12-05: each page offers home weatherization or repair only, no help paying energy bills. "
               "Not tagged energy_assistance; the county's bill-help agency is listed instead."},
    {"name": "DCYF child care primary contact phone (data.wa.gov was8-3ni8, primarycontactphonenumber)", "url": "https://data.wa.gov/d/was8-3ni8",
     "reason": "Only 252 of 2,543 licenses have it (checked 2026-12-05), and it belongs to a named contact person whose name we "
               "drop for privacy, so it may be a personal number. Not used; rows link to findchildcarewa.org instead."},
    {"name": "Hours for WIC clinics, Head Start, NPPES, coordinated entry, FindTreatment.gov and Apple Health ride brokers", "url": "",
     "reason": "Checked 2026-12-05: none of these official sources publishes opening hours (WIC GIS 'Additional_Info' holds site "
               "names only; HCA's broker table and helpmegrowwa.org/hotline and perinatalsupport.org give no hours). Hours stay "
               "blank rather than guessed."},
    {"name": "DSHS Telecommunication Equipment Distribution (free phones for Deaf, hard of hearing, speech disability)", "url": "https://www.dshs.wa.gov/altsa/office-deaf-and-hard-hearing",
     "reason": "Pending: the program page link found (dshs.wa.gov/node/6310) now opens an unrelated letter after the DSHS site "
               "move; add from ODHH's current page once found."},
    {"name": "DSHS Community Services Office outstations at tribal facilities (11 of 62 offices)", "url": "https://www.dshs.wa.gov/office-locations",
     "reason": "Left out: a state list, not the tribe's own page (tribal rule of 2026-12-06); DSHS's own locator lists them."},
    {"name": "More-resources pass 2026-12-05: 211-derived listings", "url": "https://ccwa.doh.wa.gov/",
     "reason": "ccwa.doh.wa.gov, pprs.doh.wa.gov and search.wa211.org listings share WA 211 record ids (211-derived); "
               "used for none of the new rows, not even as discovery."},
    {"name": "More-resources pass 2026-12-05: stale or wrong pages", "url": "",
     "reason": "occda.org is a Michigan dispatch agency, not the WA org searched for. Jefferson County Public Health's NFP page "
               "is a 2017 notice (stale). WSDOT public transportation phone directory PDF is dated Feb 2024 (older than ~2 "
               "years). Perinatal Support Washington's for-parents page (online therapy, PERC) carries a 2021 footer and "
               "COVID-era notes, so those programs were not added (the Warm Line row stays). pwfc.org is a fan club, not a "
               "parenting org. OCLA's foreclosure line number is cut off on the page, so it was not added."},
    {"name": "More-resources pass 2026-12-05: not added by our rules", "url": "",
     "reason": "Tribal: Spokane Tribal Network, Port Gamble S'Klallam diaper program, and the Cowlitz, Lummi, Suquamish, "
               "Tulalip and Nisqually rows of the DCYF home visiting list (state list, not the tribes' own pages). Individual practitioners: "
               "I Hear You Sis (one doula's paid service, no service area stated). Thurston 'Together We Parent' "
               "(postponed on the county page). Seattle Conservation Corps (job training) left out of the WSCAP list. Oasis Youth Center (LGBTQ+ youth center) not added: its page states no age range, so recommend.py could not keep it from adults."},
    {"name": "More-resources pass 2026-12-05: could not be read", "url": "",
     "reason": "qlawfoundation.org returned 403; spokanetransit.com and intercitytransit.com returned 403; C-TRAN, Kitsap "
               "Transit and Pierce Transit fare URLs tried returned 404; Latinos en Spokane comadres page 404; South Sound "
               "Parent to Parent, Community Minded Enterprises, Living Well Kent and First Legal Clinic domains tried did not "
               "resolve; Odyssey Youth Movement domain tried did not resolve; Timberland and several other legal aid pages "
               "were not read. None added; re-try with correct URLs."},
    {"name": "Gap-fill pass 2026-12-05: safety sources", "url": "https://www.wcsap.org/",
     "reason": "wcsap.org now serves unrelated spam (domain no longer the coalition's site); the WCSAP program list was taken "
               "from the Washington Courts bench guide appendix instead. OCVA crime victim directory URLs tried and DSHS DV "
               "page node/3173 returned 404."},
    {"name": "Gap-fill pass 2026-12-05: diaper and baby supply leads not added", "url": "",
     "reason": "Grays Harbor County Public Health diaper bank network: only a May 2024 news post, no current program page. "
               "Pregnancy Aid of Snohomish County (Everett, Arlington): faith-based pregnancy aid listed by the Snohomish "
               "Health District; pending team decision on crisis pregnancy centers. Lewis County Diaper Bank (Cooks Hill), "
               "Crossroads Resource Center and Akin Walla Walla diapers: found only in 211-derived or directory listings. "
               "kidvantage.org, aiccinw.org, crossroadsresourcecenter.org and moseslakefoodbank.org did not resolve; "
               "CIELO's diaper page has no readable text (script-rendered); lowercolumbiacap.org, WAGAP and PAVE pages "
               "read do not mention diapers. Help Me Grow WA, Palouse Resources and similar directories are not used as "
               "fact sources. firststepfamily.org has a TLS hostname mismatch (firststepfamilysupport.org used). "
               "helpinghandoakharbor.org did not resolve."},
    {"name": "Gap-fill pass 2026-12-05: perinatal emotional support leads not added", "url": "",
     "reason": "Providence St. Mary Mother/Baby Support Group (Walla Walla) meets at Birthright of Walla Walla: pending team "
               "decision on crisis pregnancy center venues. Chelan-Douglas New Parent Support Group listings on the PS-WA "
               "calendar describe spring 2026 cohorts (out of date). Perinatal Support Washington event series last updated "
               "2022 (Richland, Yakima, Longview, Bingen, Stevenson groups) not used without a current calendar date. Step by "
               "Step perinatal group: no location or schedule stated. Skagit County perinatal resources PDF did not download. "
               "Yakima: no current perinatal group found on an official page. Private therapists and directories (Zencare, "
               "Psychology Today, PSI directory, Parent Trust search) not used."},
    {"name": "CMS Provider of Services file (QIES, 2026 releases)", "url": "https://data.cms.gov/provider-characteristics/hospitals-and-other-facilities/provider-of-services-file-hospital-non-hospital-facilities",
     "reason": "Checked 2026-12-05: the Q3 2026 file holds only hospitals for WA (219 rows, category 01); rural health "
               "clinics are no longer in it. Used CMS Rural Health Clinic Enrollments instead (sources/cms_rhc.py)."},
    {"name": "Gap-fill pass 2026-12-05: community action agency housing statements not used", "url": "",
     "reason": "Opportunity Council rental assistance is at capacity until February 2027 (not tagged). BMAC's rent help "
               "found is SSVF (veterans only). CAC of Lewis, Mason and Thurston: Thurston rental program suspended; no "
               "current rent program stated for Lewis or Mason. SNAP rapid rehousing is for single adults. Kitsap's "
               "Housing Solutions Center refers to rent help rather than giving it. Skagit's winter shelters are "
               "volunteer-run (not the agency). Pages read for CDCAC, Coastal CAP, Lower Columbia CAP and MDC state no rent "
               "or shelter program; ncac-wa.org did not resolve."},
    {"name": "Colfax Food Pantry (Whitman County)", "url": "",
     "reason": "No own site found. Only a Whitman County Gazette column (April 2026) and directory listings with "
               "conflicting hours and a closed operator (Council on Aging); not added until a current official page exists."},
    {"name": "Resources round 3 (2026-12-05): transit leads not added", "url": "",
     "reason": "Grays Harbor Transit states it is free only through 2026. Everett Transit Route 12 fare-free ends Dec 31, 2026. "
               "Okanogan Transit ($1 fare) and Pullman Transit (general public pays) offer no adult fare help; Ben Franklin, "
               "Yakima, Kitsap and Clallam reduced fares are for seniors and riders with disabilities (RRFP), not income. "
               "pfp.org (People for People) disallows our crawler in robots.txt; spokanetransit.com and Skamania County "
               "returned 403; colt-transit.org, asotincountytransit.com and wahkiakumcountywa.gov did not resolve; Island "
               "Transit and Jefferson Transit pages read show no fare statement (script-rendered); Special Mobility Services "
               "shuttle pages state no fare."},
    {"name": "Resources round 3 (2026-12-05): diaper, Dari and family support leads not added", "url": "",
     "reason": "St. James Family Center (Cathlamet) diapers: only 211/DOH-directory listings (211-derived) and its own "
               "site refused connections. LCSNW Bremerton Family Center pages now redirect to the LCSNW home page (no "
               "current statement). Commerce WA Diaper Program 2026-27 grantee list names organizations only, no "
               "locations or how families get diapers. Grays Harbor County Public Health diaper network: only a May 2024 "
               "news item, no current access details. ACF diaper pilot 'How to Enroll' sheet (Lower Columbia CAP) is "
               "undated and did not download. Salvation Army Wenatchee and Catholic Charities Central WA baby items: "
               "211 listings only. KidVantage serves families through partner agencies; its site did not resolve. ReWA "
               "counseling languages (Dari, Pashto) are stated on a City of Tukwila resource page, not ReWA's own; ReWA's "
               "own page only offers a Dari/Pashto download. Lincoln County Family Resource Center: only a library "
               "links page. Babies in Need (Clark-based): service area unclear on any official page."},
    {"name": "Seattle mutual aid poster leads (Barn Sour map, Winter 2025), checked 2026-12-05", "url": "",
     "reason": "Poster used as a lead list only; none of the 12 groups has a current own page stating what it offers, where "
               "and when. Black Star Farmers: own site (blackstarfarmers.org) names mutual aid as part of its mission but "
               "gives no distribution, place or time. Green Light Project: no own site (Awesome Foundation grant page and "
               "guides only). West Seattle Mutual Aid Party: Patreon only; describes propane, water and survival goods "
               "for unhoused neighbors but no place, time or way to ask for help. White Center Solidarity: Action Network "
               "group page states a mission only. Single Spark Seattle: Patreon posts and the Mutual Aid Hub Seattle "
               "directory only. ChuMinh Tofu / The Eggrolls Sunday meals: news articles, a college flyer and directories "
               "with conflicting addresses and times; no own page. South King County & Eastside Mutual Aid: request form "
               "marked paused and GoFundMe retired. Long Haul Mutual Aid Kitchen: Instagram, email and directories only. "
               "Auburn Mutual Aid: its own Open Collective page says it is archived and no longer active. Redmond Food "
               "Not Bombs: directory listings only, with conflicting days. Mask Bloc Seattle and WashMasks: no own site "
               "found (a Google Doc and Instagram for Mask Bloc; nothing for WashMasks), and free masks match no need in "
               "our taxonomy (out of scope). The Mutual Aid Hub Seattle distro calendar is itself a directory of other "
               "groups, so it is not used as their source."},
    {"name": "Thrift and clothing leads, round 3 (2026-12-05)", "url": "",
     "reason": "Magpie Thrift (magpiethriftseattle.com): retail, no free program (home, about and community partners "
               "pages show sales, gift cards and rewards; profits fund Everly Seattle). St. Vincent de Paul Seattle/King "
               "County thrift vouchers and Food and Clothing Bank: svdpseattle.org refused our requests (HTTP 511), and "
               "the details found are 211/King County directory listings only. Goodwill: the clothing voucher program "
               "found is Goodwill of Greater Washington (DC area), not Washington State; no voucher program on Evergreen "
               "Goodwill's pages. Pierce County Juvenile Court clothing list (Just Threads, Youth to Teen Essentials, New "
               "Beginnings Closet, St. Francis House): county page gives no address or hours for Just Threads, the "
               "Shelton closet is for foster, kinship and adoptive children only, and New Beginnings lists only a "
               "personal contact; not added without each program's own page."},
    {"name": "Immigrant, language, legal and breastfeeding leads, round 4 (2026-12-05)", "url": "",
     "reason": "La Leche League of Washington group pages (lllwa.org/groups): most group pages still say in-person "
               "meetings are suspended for COVID-19 or the group is on hold, the contacts are individual volunteers' "
               "personal phones and emails (we do not record personal names or emails), and the groups index carries an "
               "unrelated spam link, so the site is not treated as current. Filipino Community of Seattle: the food "
               "pantry on its own page is for seniors (weekly senior lunch and pantry items); no Tagalog service "
               "statement found. Legal Voice: policy advocacy, a resource library and know-your-rights events; no direct "
               "legal service for individuals on its own pages. Somali Family Safety Task Force (sfstf.org): TLS "
               "certificate error, not fetched. Chardi Kala Project and CANA (Arab-American community) sites did not "
               "resolve. Refugee and Immigrant Services Northwest: says it serves 40 languages but lists none, and its "
               "Olympia page returned 404. Manit (Marshallese American Network): found only on a government events "
               "listing, no own page with services. No own-page Marshallese (King), Tagalog (Pierce), Arabic (Thurston), "
               "Punjabi (Benton/Whatcom), Pashto (Chelan) or Mixteco/Mam service was found, so those stay known gaps. "
               "KCSC (Korean Community Service Center): added, but its pages do not say services are given in Korean, "
               "so no language is recorded; it is marked culturally specific instead."},
    # Round 22 (disability services)
    {"name": "Center for Independence (Lakewood)", "url": "https://www.cfi-wa.org/",
     "reason": "Website under construction on 2026-12-04; nothing to check what it offers today. Retry later."},
    {"name": "Spokane Center for Independent Living", "url": "https://www.scilwa.org/",
     "reason": "Site failed to load (SSL error) on 2026-12-04; not checked. INDEx (Disability Action Center NW) covers Spokane."},
    {"name": "Northwest Services for Independent Living", "url": "https://www.nwsil.org/",
     "reason": "Site did not resolve (DNS) on 2026-12-04; not checked."},
    {"name": "Washington State Independent Living Council", "url": "https://silc.wa.gov/",
     "reason": "Site did not resolve (DNS) on 2026-12-04; not checked."},
    {"name": "DSHS Office of the Deaf and Hard of Hearing regional service centers", "url": "https://www.dshs.wa.gov/altsa/office-deaf-and-hard-hearing",
     "reason": "Pages returned 404 on 2026-12-04; not checked. Hearing, Speech & Deaf Center is added instead."},
    {"name": "DDA local office list", "url": "https://www.dshs.wa.gov/dda/find-dda-office",
     "reason": "Office page returned 404 on 2026-12-04; the three regional intake lines from the DDA eligibility page are used."},
    {"name": "Arc of Whatcom County (home page)", "url": "https://www.arcwhatcom.org/",
     "reason": "Mission statement only, last dated 2023; Parent to Parent of Whatcom (same agency) is used from the Arc of Washington list."},
    {"name": "Kittitas County Parent to Parent blog", "url": "http://kc-p2p.blogspot.com/",
     "reason": "Stale blog; the program is used from the Arc of Washington coordinator list instead."},
    {"name": "Kitsap County Parent Coalition", "url": "https://www.kitsapcountyparentcoalition.org/",
     "reason": "Same sponsor (Holly Ridge Center) and phone line as Kitsap Parent to Parent, which is added."},
    {"name": "Spina Bifida Advocates of Washington State", "url": "http://www.sbaws.org/",
     "reason": "Awareness and events only; no service to refer someone to."},
    {"name": "Parent to Parent of Chelan/Douglas, Yakima and Lincoln counties", "url": "https://arcwa.org/p2p-coordinator-information/",
     "reason": "Only staff cell or direct lines listed (Chelan/Douglas, Yakima) or coordinator TBD (Lincoln); we don't publish personal numbers. The statewide Parent to Parent line covers them."},
    {"name": "The Lighthouse for the Blind", "url": "http://thelighthousefortheblindinc.org/",
     "reason": "Employer of people who are blind, not a service people can be referred to for support."},
    {"name": "Easterseals Washington, Roots2Wings, Helping Families Cope (DOH list)", "url": "https://doh.wa.gov/you-and-your-family/disability-organizations",
     "reason": "Mainly therapy or programs for children, or a private LLC; not checked this round."},
    # Round 23 (gap fill) leads not used.
    {"name": "NAMI Washington Coast", "url": "https://www.namiwa.org/local-affiliates",
     "reason": "Listed with an out-of-state (770) number and no website we could check; not added."},
    {"name": "NAMI Tri-Cities and NAMI Kittitas County phone lines", "url": "http://www.namitricities.org",
     "reason": "The only numbers shown are crisis lines, not the affiliate's office line; rows added without a phone."},
    {"name": "DSHS ODHH regional case manager video-phone and text lines", "url": "https://www.dshs.wa.gov/administrations-and-offices/office-deaf-and-hard-hearing/case-management-services",
     "reason": "Each is a named staff member's direct line; we use the office Voice/TTY line (800) 422-7930."},
    {"name": "Babies In Need appointment line", "url": "https://www.babiesinneed.org/",
     "reason": "Out-of-state (406) number that may be a volunteer's personal phone; the row uses the church office line."},
    {"name": "Grays Harbor County Public Health Diaper Bank Network", "url": "https://www.healthygh.org/latest-news/2024/5/16/in-diaper-pinch-county-rolls-out-network-of-supply",
     "reason": "Only a 2024 news item; funding was described as limited and no current program page was found."},
    {"name": "Beach Bum Diaper Bank (Pacific County)", "url": "https://www.chinookobserver.com/news/keeping-bums-dry-one-diaper-at-a-time/article_25c77500-df00-11e9-8a04-87c3985d39de.html",
     "reason": "Only a 2019 news article naming the founders; no current program page."},
    {"name": "St. Vincent de Paul Clarkston baby supplies and Life Choices Clinic", "url": "https://resources.helpmegrowwa.org/",
     "reason": "Found only in directory listings (Help Me Grow, a 2017 PDF); no page of the organization's own to check."},
    {"name": "Commerce Diaper Program 2026-27 grantees", "url": "https://www.commerce.wa.gov/community-initiatives/wa-diaper-program/",
     "reason": "No grantee in the counties still missing a diaper bank."},
    {"name": "Hope Plaza website", "url": "https://www.hope-plaza.org/",
     "reason": "Its own site does not mention diapers; the row cites the Mason County Public Health food bank list instead."},
    {"name": "CIELO (Thurston, Mason, Lewis)", "url": "https://www.cieloprograms.org/general-9-1",
     "reason": "Page loads its text by script; nothing readable to check."},
    {"name": "Autism Society of Washington", "url": "",
     "reason": "Says it is rebuilding; no current service to refer to."},
    {"name": "Square Pegs and Across the Spectrum (autistic adult groups)", "url": "",
     "reason": "Found only on Meetup or a third-party listing; no page of their own."},
    {"name": "Joyce L Sobel Family Resource Center and WAGAP (diapers)", "url": "https://jlsfrc.org/; https://sjifrc.org/; https://www.wagap.org/what-we-do",
     "reason": "Their pages do not mention diapers; not added as diaper sources."},
    # Round 6 (new needs and the Kaiser screener's home problems)
    {"name": "American Red Cross Northwest Region Home Fire Campaign (free smoke alarms)", "url": "https://www.redcross.org/local/washington/about-us/our-work/home-fire-campaign.html",
     "reason": "Page says new individual installation requests are paused; not added until it reopens. No other checked free smoke alarm source yet."},
    {"name": "Seattle Fire Department free smoke/CO alarms", "url": "https://seattle.gov/fire/safety-and-community/smoke-and-carbon-monoxide-alarms",
     "reason": "Only for Seattle homeowners 65 and older on a low income; renters are excluded, so it does not fit our users."},
    {"name": "WorkSource office locator", "url": "https://seeker.worksourcewa.com/",
     "reason": "Returns 404 to automated requests; WorkSource offices come from the DSHS BFET provider list instead."},
    {"name": "BrightSpark Kaleidoscope facilitator contacts", "url": "https://www.brightspark.org/kaleidoscope/",
     "reason": "Each group page lists a facilitator's own name, phone and email; we keep the group, place and time only."},
    {"name": "SBCTC Basic Education for Adults provider phones", "url": "https://www.sbctc.edu/colleges-staff/programs-services/basic-education-for-adults/providers",
     "reason": "Phones in the table are named deans' and directors' lines; rows keep the address only."},
    {"name": "Commerce Home Rehabilitation Grant agency contacts", "url": "https://www.commerce.wa.gov/weatherization/hrgp/",
     "reason": "Contacts are named staff lines and emails; the program is added to the same agencies' weatherization rows, which use the agency line."},
    {"name": "Tribal weatherization and home repair programs (Spokane Indian, Yakama Nation, Lummi, Skokomish housing)", "url": "https://www.commerce.wa.gov/weatherization/",
     "reason": "Tribal: listed by a third party; add only from the tribe's own page (rule of 2026-12-06)."},
    {"name": "DDA office serving the Colville Reservation; Northwest Indian College and Inchelium BFET sites", "url": "https://washingtoncommunitylivingconnections.org/consumersite/connect/",
     "reason": "Tribal: listed by a third party; add only from the tribe's own page (rule of 2026-12-06)."},
    {"name": "Disability Action Center - NW (Moscow and Lewiston, Idaho)", "url": "https://washingtoncommunitylivingconnections.org/consumersite/connect/",
     "reason": "Offices are in Idaho; left out."},
    {"name": "WSDOT statewide public transportation directory (PDF)", "url": "https://wsdot.wa.gov/business-wsdot/grants/public-transportation-grants/public-transportation-contacts",
     "reason": "PDF only, which our quote checker cannot read; transit rows cite each agency's own page. WSDOT staff contacts are personal."},
    {"name": "Spokane Transit, Whatcom Transportation Authority, Yakima Transit, Asotin, Pullman, Skamania, Klickitat and Wahkiakum transit pages", "url": "",
     "reason": "Blocked (403), not found, or no text to quote at fetch time; Spokane and Whatcom keep the transit rows from earlier rounds."},
    {"name": "wa.gov public transportation guide", "url": "https://wa.gov/how-to-guides/use-public-transportation",
     "reason": "robots.txt disallows automated access."},
    {"name": "Commerce eviction rent assistance county list", "url": "https://www.commerce.wa.gov/",
     "reason": "Lists found are from the COVID-era program that ended; current page sends people to 2-1-1, which we do not use."},
    {"name": "LifeStance and Psychology Today autism groups (Spokane)", "url": "",
     "reason": "Therapist-run groups found only on commercial directories; no page of the group's own to check."},
    {"name": "Washington Autism Alliance provider directory", "url": "https://washingtonautismalliance.org/resources/business-providers/",
     "reason": "Third-party directory of private providers; not used as a source."},
    # round 7
    {"name": "Kittitas County Fire District 7 free smoke alarms", "url": "https://www.kcfd7.org/free-smoke-alarms-available",
     "reason": "Page only points to Red Cross smoke alarm requests, which are paused; no program of its own to check."},
    {"name": "Kennewick Fire smoke alarm battery help", "url": "",
     "reason": "Battery replacement for existing alarms only, through the paused Red Cross program; not a free-alarm program."},
    {"name": "Winfield Foley Fire Protection District smoke detectors", "url": "",
     "reason": "In Missouri, not Washington."},
    {"name": "Everett Fire, South County Fire, Clark-Cowlitz Fire Rescue (ccfd6) and Red Cross Northwest smoke alarm pages", "url": "",
     "reason": "Blocked (403), not found (404) or timed out at fetch time; nothing to quote."},
    {"name": "Puget Sound Fire (Kent) smoke alarms", "url": "https://www.pugetsoundfire.org/",
     "reason": "No smoke alarm program page found; Kent stays a known gap."},
    {"name": "Grays Harbor diaper network news story", "url": "",
     "reason": "A 2024 news article naming staff, not a current program page."},
    {"name": "Rural Resources Community Action employment and training", "url": "",
     "reason": "Page does not say which counties it serves; not added."},
    {"name": "Palouse Resource Guide and Washington Autism Alliance (autistic adults near Pullman and Wenatchee)", "url": "",
     "reason": "Directories, not service pages; no autistic adult service with its own checkable page found near Pullman or Wenatchee."},
    {"name": "ADWAS (Deaf survivors)", "url": "https://www.adwas.org/",
     "reason": "Already covered by the DSHS domestic violence program list; it is survivor services only, not general emotional support in ASL."},
    {"name": "DOH lead program pages, DOH diabetes pages, DOH birth certificates, DCS office list node, BFHD car seats, Digital Navigator program", "url": "",
     "reason": "Not found (404) or blocked at fetch time; nothing to quote."},
    {"name": "USDA, People for People, Mt Adams Transportation, Skamania County, Orcas Island pages", "url": "",
     "reason": "Blocked by robots.txt, DNS failure or not found at fetch time."},
    {"name": "WorkSource office list (PDF) and Parent Support newsletter (PDF)", "url": "",
     "reason": "PDF only; not re-tried in round 8 (the WorkSource list names staff and the newsletter is not a service page)."},
    {"name": "Seattle Fire smoke alarm program", "url": "",
     "reason": "Limited to low-income homeowners 65 and older; still left out as in earlier rounds."},
    {"name": "DOH Diabetes Prevention and Management page", "url": "https://doh.wa.gov/public-health-provider-resources/healthcare-professions-and-facilities/patient-care-resources/diabetes-prevention-and-management",
     "reason": "A provider page that sends people to 2-1-1 to find a program; no program sites of its own. 211-derived listings (ccwa) are not used."},
    {"name": "Catholic Charities Eastern Washington PREPARES (Asotin, Columbia, Garfield)", "url": "https://www.cceasternwa.org/",
     "reason": "Its own page names no counties; only a 2-1-1 listing says it serves these counties, and 211 data is not used."},
    {"name": "St Vincent de Paul Clarkston and Babies in Need (diapers)", "url": "",
     "reason": "Only found through 2-1-1 listings or news stories; no current program page of their own."},
    {"name": "Catholic Charities Eastern Washington immigration, KIND and Manzanita House", "url": "",
     "reason": "Not found (404) or DNS failure at fetch time; nothing to quote."},
    {"name": "Lutheran Community Services Northwest immigration legal services", "url": "https://lcsnw.org/",
     "reason": "Page had no service content to quote at fetch time."},
    {"name": "Refugee Women's Alliance (Arabic, Dari and Pashto counseling)", "url": "https://www.rewa.org/",
     "reason": "Those languages appear only as translated information downloads, not as languages staff serve in; language claim not made."},
    {"name": "Square Pegs autistic adult group", "url": "",
     "reason": "A Meetup page with a personal email contact; not an organization's service page."},
    {"name": "New Alliance Counseling Davenport (Lincoln County)", "url": "",
     "reason": "No official site found; Lincoln County emotional support stays a known gap."},
    {"name": "Virginia Mason Franciscan diabetes education", "url": "",
     "reason": "Page gives no location or phone to check."},
    {"name": "Providence diabetes education (Boldt)", "url": "",
     "reason": "No address in the fetched page."},
    {"name": "Ronald McDonald House Charities (NICU family support)", "url": "",
     "reason": "DNS failure at fetch time; nothing to quote."},
    {"name": "Free crib programs in Washington", "url": "",
     "reason": "No Washington crib program with its own current page found; cribs stay a known gap."},
    {"name": "Raising Girls", "url": "",
     "reason": "School-age youth program, not perinatal or parenting support."},
    {"name": "WSDOT transportation provider directory (PDF)", "url": "",
     "reason": "Lists staff personal contacts; reason from earlier rounds stands even though PDFs can now be checked."},
    {"name": "Northwest Harvest and Second Harvest food finders", "url": "",
     "reason": "JavaScript map apps with no reuse terms; used for discovery only, each pantry added from its lead agency's or its own page."},
    {"name": "Second Harvest mobile markets", "url": "",
     "reason": "Date-specific one-off events, not standing sites."},
    {"name": "Tri-Cities Food Bank (Benton and Franklin pantries)", "url": "",
     "reason": "Site failed TLS certificate check at fetch time; not fetched. Benton County food stays a known gap."},
    {"name": "WSDA COVID-era preferred food sites PDF", "url": "",
     "reason": "Dated 2021; outdated."},
    {"name": "Blue Mountain Action Council Walla Walla food flyer (PDF)", "url": "",
     "reason": "Pantry names do not extract from the PDF, so nothing could be quoted."},
    {"name": "Food banks in Adams, Asotin, Columbia and Garfield counties (Othello, Clarkston, Dayton, Pomeroy)", "url": "",
     "reason": "Found only via 2-1-1, DOH (211-licensed), third-party directories and news; no page of their own and listings disagree on hours. Known gap; their lead agency (Blue Mountain Action Council / Second Harvest) does not list them."},
    {"name": "Odessa Record, Daily World, Skamokawa Eagle, Columbia Basin Herald food bank notices", "url": "",
     "reason": "News sources, not the provider."},
    {"name": "SUN Bucks (Summer EBT)", "url": "",
     "reason": "Seasonal and applications closed now; would need school-age child gating."},
    {"name": "Kalispel Kupboard, Colville Tribes meal sites, Shoalwater, Quinault, Queets, Taholah, Squaxin and Nespelem food banks", "url": "",
     "reason": "Tribal: listed by a third party; add only from the tribe's own page (rule of 2026-12-06)."},
    {"name": "Rock Island and Waterville food bank phones; Harvest Celebration Church dinner", "url": "",
     "reason": "Contacts look like personal cell or home lines; dropped (rows kept without phone where an address and hours exist)."},
    {"name": "Trinity UMC Second Helping (Colville)", "url": "",
     "reason": "For unhoused youth only."},
    {"name": "Connections Recovery Cafe", "url": "",
     "reason": "For people in recovery only."},
    {"name": "Senior-only and paid meals (Hub Senior Center, Northport Bible dinner, Skagit and Grays Harbor senior centers, FISH Senior Nutrition)", "url": "",
     "reason": "Seniors only or paid; not for pregnant or postpartum clients in general."},
    {"name": "Saints Pantry Food Bank (Shelton) on the Coastal Harvest list", "url": "",
     "reason": "Listed address is a copy of another agency's address; not used."},
    {"name": "Lewis County food banks without hours or phone (HUB-City, Pe Ell, SOMMA, Toledo, Winlock-Vader, White Pass)", "url": "",
     "reason": "Coastal Harvest list gives no hours or phone; not actionable, left out."},
    {"name": "Grays Harbor College Harbor Landing pantry", "url": "",
     "reason": "For students."},
    {"name": "Community Covenant Food Bank (Clear Lake)", "url": "",
     "reason": "No address; by appointment through another agency."},
    {"name": "Port Angeles Food Bank market hours", "url": "",
     "reason": "Row already exists from an earlier source; hours not changed this round."},
    {"name": "Yakima Valley Farm Workers Clinic pages (Toppenish dental, behavioral health, NCAC)", "url": "https://www.yvfwc.com/",
     "reason": "The site refuses automated requests (HTTP 403), so quotes cannot be checked; its Toppenish clinic stays as the HRSA record. NCAC housing and classes were taken from the Yakima County resource list instead."},
    {"name": "Astria Toppenish Hospital maternity", "url": "https://www.astria.health/",
     "reason": "Labor and delivery closed in January 2023; no current prenatal, lactation or birth class page for Toppenish. Nearest birth center is Sunnyside (about 28 km), outside the 10-mile check."},
    {"name": "Pahto Public Passage (Yakama Nation transit) and Yakama Nation food distribution", "url": "",
     "reason": "Tribal: listed by a third party; add only from the tribe's own page (rule of 2026-12-06); the transit contact page also returned 404."},
    {"name": "Noah's Ark shelter address (Wapato) and Iniitnu't winter shelter (Toppenish)", "url": "",
     "reason": "No shelter addresses; Noah's Ark day services kept without an address."},
    {"name": "Lower Valley Community Resource Guide (YVCC PDF)", "url": "https://www.yvcc.edu/",
     "reason": "robots.txt disallows fetching."},
    {"name": "FUSION Federal Way housing", "url": "https://fusionhousing.org/",
     "reason": "Page came back in an encoding the checker cannot read; nothing to quote."},
    {"name": "St. Theresa's emergency services (Federal Way)", "url": "https://www.sttheresafw.org/",
     "reason": "The parish site no longer describes the rent, utility and motel help the city list names."},
    {"name": "MSC Baby Cupboard (diapers) and Federal Way Senior Center food bank", "url": "",
     "reason": "Diapers found only in 2-1-1 or county directory listings; the senior center food bank is for seniors."},
    {"name": "City of Federal Way 'Guide to Human Services' PDF", "url": "",
     "reason": "Undated older guide; the city's current Where to Find Help page and providers' own pages used instead."},
    {"name": "East African Community Services, Vietnamese Friendship Association, Seattle utility discount program, SPL hotspot lending, NeighborCare Rainier Beach, ICHS Holly Park", "url": "",
     "reason": "Site unreachable (DNS failure, refused connection) or page not found (404) at fetch time; nothing to quote."},
    {"name": "KWA staff direct lines", "url": "",
     "reason": "Personal staff numbers dropped; main office line used."},
    {"name": "Tri-Cities Food Bank (Benton and Franklin pantries), retried round 11", "url": "https://www.tricitiesfoodbank.org/",
     "reason": "The site returned an empty page to our fetcher again (no text to quote); Benton and Franklin keep the food rows from earlier rounds."},
    {"name": "Spokane Center for Independent Living (SCIL), retried round 11", "url": "",
     "reason": "No reachable official site: scilinc.org is an unrelated project and scilwa.org failed its security certificate; directory listings (211, ASKJAN, Cause IQ) are discovery only."},
    {"name": "NWSIL (independent living, northwest WA), retried round 11", "url": "https://www.nwsil.org/",
     "reason": "The domain does not resolve and no official site was found; directory listings only."},
    {"name": "Center for Independence (Lakewood), retried round 11", "url": "https://cfi-wa.org/",
     "reason": "The site is being rebuilt and shows only an 'updating our website' notice, with no service text to quote."},
    {"name": "Spokane Transit reduced fares and Ben Franklin Transit, retried round 11", "url": "https://www.spokanetransit.com/fares/reduced-fares/",
     "reason": "spokanetransit.com returned 403 again; ben-franklin-transit.com did not resolve."},
    {"name": "Thurston County rent assistance at Community Action Council", "url": "https://caclmt.org/eviction-rental-assistance-program-timeline/",
     "reason": "The page says Thurston rent assistance (ERAP and T-RAP) is closed and CAC no longer provides these services in Thurston County; the newer programs it names were not checked this round."},
    {"name": "Snohomish County rental assistance", "url": "",
     "reason": "Only 2021-era county pages and news reports, with applications through 2-1-1; no current program page found."},
    {"name": "Community Health Center of Snohomish County dental clinic addresses", "url": "https://www.chcsno.org/locations/",
     "reason": "The locations page lists clinic names without addresses we could quote, so the dental row is county-wide with the phone line."},
    {"name": "Round 11 duplicates removed (Clark and Kitsap housing lines)", "url": "https://hsc-swwa.org/find-help/",
     "reason": "Housing Solutions Center hotline (Clark) and Kitsap Housing Solutions Center were already in the data as Commerce coordinated-entry rows (same lines); the round 11 curated copies were removed."},
    {"name": "Emerald City guide 2026-12-05 batch: not reachable or blocked", "url": "",
     "reason": "Sites that failed or blocked our fetcher, so nothing could be checked: Benefits Law Center and Ukrainian Community Center (certificate errors), Dress for Success Seattle, St. James Cathedral, Therapeutic Health Services (thswa.org), CISC and Camp United We Stand (domain does not resolve), Housing Justice Project and Key Recovery (no route), Planned Parenthood, UW Medicine (Harborview, Maternal and Infant Care Clinic), MAPS, Q-Law, Sacred Heart, Real Change, Seattle NA and FCC Lifeline (403), Rainier Recovery (404), Tukwila Pantry (domain expired), VA Puget Sound (does not resolve)."},
    {"name": "Emerald City guide 2026-12-05 batch: not for the people this tool serves", "url": "",
     "reason": "Seniors only: Des Moines/Normandy Park Senior Center, Kawabe House, SHAG, IDIC, NAPCA, South Park Senior Center, Full Life Care, Sound Generations/Hyde Shuttle, GenPRIDE. Veterans only: VA CRRC, DAV, Compass veterans centers. Men or single adults: Bread of Life, Union Gospel Mission men's shelter, United States Mission, PorchLight, Operation Nightwatch, DESC. Youth only: ROOTS, Teen Feed, You Grow Girl, Mockingbird Society, Northwest Education Access (youth, no age range stated). Single women's housing: Hospitality House, Sophia Way, Jubilee transitional housing (clothing boutique added)."},
    {"name": "Emerald City guide 2026-12-05 batch: out of scope or no direct service", "url": "",
     "reason": "Criminal legal and reentry: Federal Public Defender, Northwest Community Bail Fund, Freedom Project, Interaction Transition, Native American Reentry Services, Weld, Pioneer Human Services, Mothers for Police Accountability. Advocacy, research or membership bodies: Columbia Legal Services, CAIR-WA, OneAmerica, MLK Labor, Seattle Jobs Initiative, Unemployment Law Project (no intake text), Hepatitis Education Project. Housing authorities and landlords (waitlists, no tag): KCHA, Seattle Housing Authority, Bellwether, Mercy, Plymouth, Muslim Housing Services, Housing Search NW, encampments (Nickelsville, SHARE/WHEEL). Mutual-help meetings and recovery housing: AA Intergroup, NA, Gamblers Anonymous, Oxford House, Praisealujah, gambling helplines. Paid or private care: Doney Coe, Greenwood/Pacific Paws, Roanoke Park Counseling, Multicultural Counselors directory, Samaritan Center, Express Credit Union, King County Law Library, tool libraries, The Bikery, Bike Works."},
    {"name": "Emerald City guide 2026-12-05 batch: pages lack what a row needs", "url": "",
     "reason": "No schedule, address or service text to quote: Ballard First Lutheran (Sunday dinners), Bethany Community Church, First Covenant, First United Methodist, St. Andrew's, Edible Hope (St. Luke's), Gethsemane/Welcome Table, Transform Burien, Hunger Intervention Program (refers to 211), Salvation Army Seattle (only a staff email), Recovery Cafe (members only, no addresses), Chief Seattle Club (members only), Dispute Resolution Center (general mediation), Link to Care WA, IKRON, Cares of WA (no address), Helping Link, Navos/MultiCare, Valley Cities, Washington Recovery Helpline, Urban League, University Heights, Seattle Dogs, YMCA, Peer Seattle, POCAAN (contact is a staff direct line), La Esperanza (email only), Trans Lifeline, BlackLine, 988 and National DV Hotline (national lines; WA lines already in data), TechConnect WA (on hiatus), Gifts of Hope (seasonal, closed), KCRHA access points (already present as coordinated-entry rows), City of Bellevue utility help (no program page reached), REST and OPS (specialized survivor services, no matching tag)."},
    {"name": "Round 12 Seattle congregations: no program page or no quotable schedule", "url": "",
     "reason": "Kent Lutheran (Kent Community Supper), Gurdwara Singh Sabha of Washington (langar times not on its site), Bethany Community Church and Luther's Table (pages render no text to quote), Transform Burien (no text), Blessed Sacrament Sunday meal (no meal page; its food bank is already in), Idris Mosque (no food program), Salvation Army Renton (no program schedule on the page). Congregations are added only from their own program page."},
    {"name": "Round 12 Seattle congregations: blocked or unreachable", "url": "",
     "reason": "MAPS / MAPS-MCRC Redmond (403), St. Vincent de Paul Seattle/King County helpline (511), Emerald City SDA church (domain does not resolve), Calvary Chapel South baby pantry (domain does not resolve), Renton city food resources page (403)."},
    {"name": "bethanypres.org (Bethany Presbyterian Church, Queen Anne)", "url": "https://www.bethanypres.org/",
     "reason": "The domain now carries unrelated law-firm articles, not the church; nothing from it can be used."},
    {"name": "Round 12 already present (not re-added)", "url": "",
     "reason": "Already in the data: Blessed Sacrament, Phinney Ridge, Queen Anne at Sacred Heart, St. Mary's and First AME food banks; St. Vincent de Paul and Salvation Army Greenwood food banks; Jewish Family Service food bank; Community Lunch on Capitol Hill; St. Francis House; The Bridge Care Center; Immanuel Community Services; Clothes For Kids (Snohomish)."},
    {"name": "Round 12 gap leads not added", "url": "",
     "reason": "Common Good Tacoma (no service program on its page); Share Vancouver HEN hygiene kits (only for HEN households referred by DSHS); Tacoma-Pierce, Spokane, Snohomish and Clark health department immunization pages (send people to providers or pharmacies, no clinic of their own; pharmacies named there are re-lists); Clark County dental resources brochure (re-list); PeaceHealth Southwest diabetes page (403); MultiCare diabetes page (404); Jewels Helping Hands, Bethany Compassion Center, Shower to the People, YMCA of Snohomish County, LASA and Free Clinic of SW Washington (domains did not resolve)."},
    {"name": "Round 13 leads not added: wrong group or no program", "url": "",
     "reason": "Seattle Fire free smoke alarms (homeowners 65 and older only); Puget Sound Fire (no smoke alarm program page); Clark County Safe Kids (no car seat details; clarksafekids.com returns 404); no WA crib program found from an official source."},
    {"name": "Round 13 leads not added: page lacks the claim", "url": "",
     "reason": "Spokane Regional, Snohomish and Yakima health district WIC pages (no breast pump text); Pierce County Library (no hotspot text); Afghan Health Initiative (site renders no text); Southwest Youth & Family Services and WCCDA (no Mam language stated); no Mixteco or Mam organization page found; Providence Safe Kids phone (only a staff line, so the row has none)."},
    {"name": "Round 13 leads not added: blocked or unreachable", "url": "",
     "reason": "Tacoma-Pierce, King, Clark, Thurston and Kitsap WIC pages (404 or 403); KCLS, Sno-Isle, Fort Vancouver Regional, Seattle Public and Spokane Public library hotspot pages (404, 403 or domain does not resolve); Mary Bridge immunization page (404); Everett Presbyterian, Bethany Compassion Center, Shower to the People and YMCA of Snohomish County shower pages (not found)."},
    {"name": "Round 14 online communities and plan extras not added", "url": "",
     "reason": "Discord servers found only through listing sites (Disboard, discord.me, discordbotlist) are discovery-only and none was linked from an organization's own site with stated rules; one-person servers (e.g. a 7-member postpartum server) are out. PSI general Perinatal Mood Support group left out because it duplicated the Perinatal Support Washington Warm Line (PSI's WA chapter, already in) and pushed it out of the top 3. UnitedHealthcare Apple Health extras page blocks automated fetching (403), so its quotes cannot be re-checked; Molina's value-added-benefits and pregnancy pages return 404; CHPW's breast pump is the standard Apple Health benefit already covered, not a plan extra; Coordinated Care's phone program is the Lifeline discount already in."},
    {"name": "Round 14 leads not added: page lacks what a row needs", "url": "",
     "reason": "North Central Regional Library hotspots (2020 news post only, no current lending page); Sea Mar farmworker promotores (no list of languages its staff speak, so it cannot fill the Mixteco or Mam gaps); Filipino Community of Seattle (no language stated; food program is for seniors); LCSNW page found was not the Angle Lake center; Pierce County Project Access (coverage, already a covered need); community college basic-needs centers (students only); Iraqi Community Center Kent (2017 news only, no site). No Mam, Mixteco, Marshallese, Tagalog, Arabic, Punjabi or Pashto speaking service found on an organization's own page."},
    {"name": "Round 14 retries of earlier rejected leads", "url": "",
     "reason": "Retried once: KCLS, Sno-Isle and Fort Vancouver library hotspot pages, Tacoma-Pierce, Clark and Thurston WIC pages (404 again); Afghan Health Initiative (still no text). King County WIC breast pumps now added from the Public Health page found by search; Seattle and Tacoma library hotspots added."},
    {"name": "Round 15: smoke alarm programs not added", "url": "https://www.redcross.org/local/washington/about-us/our-work/home-fire-campaign.html",
     "reason": "Red Cross Northwest Region has paused new individual smoke alarm requests (its own notice); Everett smoke alarm page (403 to our fetcher); South County Fire (certificate error); Tacoma Fire smoke alarm page renders no text to quote; Spokane Fire program already in the data."},
    {"name": "Round 15: Seattle congregation leads not added", "url": "",
     "reason": "Bethany Community Church food bank (calendar entries only, no service text); St. Mark's Cathedral meal ministry (meals only for residents of a partner shelter); Trinity Parish supper (for its overnight shelter guests); Fauntleroy Church Welcome Table (no venue address on its page); Idris Mosque financial assistance (no matching service tag, income-verified application); Mount Zion Baptist (no program schedule on its site); Seattle Mennonite God's Li'l Acre (site renders no program text); First Covenant (outreach page has no schedule)."},
    {"name": "Round 15: language-gap leads with no stated language", "url": "",
     "reason": "No page states Marshallese, Mam, Mixteco, Punjabi, Arabic or Tagalog service for the profile areas: PICA-WA (pantry added; navigation referrals closed for the year), World Relief Thurston, LCSNW Tri-Cities, CISC (homepage names no languages). Sea Mar promotores page names Mam and Mixtec communities but not interpretation."},
    {"name": "Round 15: listing-only or third-party leads", "url": "",
     "reason": "Othello Station Pharmacy and Intergalactic Pediatrics are named on the King County vaccine page without an address; HRSA 340B contract pharmacy entries list drug pricing, not a patient service. Discovery only."},
    {"name": "Round 16: Discord and online leads", "url": "https://familyequality.org/?p=16119",
     "reason": "Family Equality's Discord help page (an org-run server with a New Parents channel) now returns 404, so its rules and audience cannot be checked; the National PTA server is for parents of teens. Disboard and discord.me listings are discovery only."},
    {"name": "Round 16: fetch failures", "url": "",
     "reason": "Seattle Utility Discount Program page (fetch failed), Tacoma Public Utilities assistance page (404), Spokane Transit reduced fare (403), C-TRAN reduced fares (404), South County Fire car seats (403), Lynnwood police car seat page (fetch failed)."},
    {"name": "Round 16: leads checked and not added", "url": "",
     "reason": "EWU Dental Hygiene Clinic (its own FAQ gives $230-$480 for a visit, not low cost); Clark College dental hygiene clinic (already in the data); Sno-Isle and Fort Vancouver library hotspots (no lending page found on their sites); Marshallese Women's Education and Health Network (no location, schedule or contact for its classes on its site); no Mam, Mixteco or Triqui service page found for King or Yakima counties."},
    {"name": "Round 17: fetch failures and robots", "url": "",
     "reason": "South County Fire car seats (403 again on retry); Clark County Free and Low-Cost Health Resources brochure (robots.txt disallows); Spokane Regional Health District tobacco and immunization program URLs (404; the current program pages offer no quit class or walk-in vaccine clinic, only occasional events); Puget Sound Fire and Puget Sound Regional Fire Authority (no smoke alarm program page); N.E.W. Family Life Services (site did not resolve)."},
    {"name": "Round 17: leads checked and not added", "url": "",
     "reason": "Safe Kids Clark County car seat program (the county page links only a flyer image, no text to check); Pierce County Library (computers and Wi-Fi in branches, no hotspot lending); Fort Vancouver Regional Libraries tax help (links and IRS office list only, no free local site of its own); Partners INW diaper bank (already in the data); SRHD no-cost vaccine clinics (occasional events only). Retried once: Sno-Isle, KCLS and Fort Vancouver library hotspots (still no lending page). No Spokane, Clark or Thurston quit-tobacco class found on an organization's own current page; the statewide Quitline row covers them. No own-page Marshallese, Mam, Mixteco, Punjabi, Pashto, Dari, Arabic or Tagalog service was found, so those stay known gaps."},
    {"name": "Round 18: fetch failures", "url": "",
     "reason": "South County Fire and Lynnwood police car seat pages (403 or fetch failed again on retry); East Grays Harbor Fire car seat page (404); Akin (522, so its Vancouver family resource center could not be checked); Seattle Shakespeare Company Wooden O page (certificate error); Frye Art Museum (403); Seattle Parks fitness page (404); YMCA of Pierce and Kitsap and YMCA of the Inland Northwest financial assistance URLs (404); Spokane, Tacoma and Pacific Northwest NA and AA sites that did not resolve."},
    {"name": "Round 18: leads checked and not added", "url": "",
     "reason": "Puget Sound Pet Food Bank (its own page says it is closed); Timberland Regional Library (computers and Wi-Fi, no hotspot lending); Lacey Fire District 3 (no car seat text on its site); Thurston County Public Health car seat street address (the program page says only 'our Lilly Road building', so no address is stored); NA helpline numbers (found only in 211-derived listings; NA World Services keeps no in-person meeting list); individual AA, NA and Al-Anon meetings (not added by design: lists change weekly, many are in homes or churches, and anonymity matters; only helplines and finders are rows, and Al-Anon is named in the recovery rows' notes); GreenStage play readings (held in a bar); Western Washington Area 72 meeting finder (serves 'Western Washington' without a county list, so its service area would be a guess); Washington School for the Deaf playgroup and FVRL storytimes (event listings only); Ethiopian Community in Seattle 'free' (not stated on its own pages, so the merged row has no cost)."},
    {"name": "Round 19: mutual aid leads not added", "url": "",
     "reason": "Mutual aid sweep around 98118, 98003 and 98948 and in Tacoma, Everett, Spokane, Vancouver, Bellingham, Olympia, Yakima, Tri-Cities and Kitsap. Not added: Emerald City Pantry fridge and a Federal Way family pantry (at private homes, run by individuals); Rainier Beach alley fridge (not on Seattle Community Fridge's own locations page); Kent Little Free Pantries group (2021 source only); Vancouver Free Fridge (GoFundMe and a 2021 news story only); Olympia Mutual Aid Partners (no access details); Olympia and Bellingham Food Not Bombs (2013 directory listings only); Tacoma Mutual Aid Collective (COVID-era pages only); Inland Northwest Mutual Aid (archived); Hilltop Action Coalition (no service text on its site). Pending, to recheck: Rainier Beach Action Coalition farm stand (undated, does not say free), Tri-Cities Mutual Aid free store (undated Open Collective page), McMicken Heights church mini pantry (not yet checked). Listing sites were used for discovery only."},
    {"name": "Round 19: fetch failures", "url": "",
     "reason": "Food is Free Tacoma (certificate error); Tacoma Food Not Bombs, Caritas Spokane Little Free Pantries, Lidgerwood Presbyterian and several Everett, Yakima and Kitsap domain guesses (domain does not resolve); Peninsula Community Health Services dental and pharmacy pages (403); East Grays Harbor Fire car seats and Wenatchee Valley YMCA scholarship page (domain does not resolve on retry)."},
    {"name": "Round 19: leads checked and not added", "url": "",
     "reason": "Central Kitsap Fire car seat checks (its own page says paused; North Kitsap's program appears only on that page); Kitsap Community Resources financial classes (page dated 2022, currency unclear); Kitsap Public Health tobacco page (points only to the state quitline, already listed); Kitsap Humane pet food (already in the data); a guessed YMCA scholarship URL that opened a Twin Cities, Minnesota page (out of state). Retried and now added: Akin (its site loads again; 7 Family Resource Centers added)."},
    {"name": "Round 20: Yakima Valley Farm Workers Clinic pages (403)", "url": "https://www.yvfwc.com/locations/toppenish-medical-dental-clinic/",
     "reason": "YVFWC's site returns 403 to our fetcher for its dental locations, women's health, gynecology and prescription assistance pages, and for the Toppenish clinic page when re-checked (it loaded once). A 403 means we do not commit, so no YVFWC dental, family planning or prescription help rows were added, including the Toppenish clinic in 98948. Retry next round."},
    {"name": "Round 20: pharmacist-prescribed birth control", "url": "https://doh.wa.gov/birth-control-and-emergency-contraception",
     "reason": "No current Washington official page (DOH, HCA or the Pharmacy Commission) found that states pharmacists can prescribe birth control, says how, or lists pharmacies; DOH's only pharmacist item is a 2021 prototype emergency contraception agreement. Not added. The statewide row covers only what DOH and HCA state: over-the-counter emergency contraception and Opill, and Apple Health coverage at the pharmacy counter."},
    {"name": "Round 20: family planning near 98948 (Toppenish)", "url": "https://doh.wa.gov/srhpclinicfinder",
     "reason": "DOH's Sexual and Reproductive Health Network list has three Yakima County clinics (Planned Parenthood Yakima and Sunnyside, Cedar River Yakima), all already in the data and all beyond 10 miles of Toppenish. No local family planning row could be added from a page we can fetch; Toppenish profiles get the statewide Family Planning Only line and the statewide emergency contraception row."},
    {"name": "Round 21: Wayside United Church of Christ free pantry (Federal Way)", "url": "https://www.waysideucc.org/",
     "reason": "A 24/7 pantry at 2000 SW Dash Point Rd is reported only by a Federal Way Mirror food guide (2025); the church's own site does not mention it. Not added."},
    {"name": "Round 21: free pantry at 520 S 317th St (Federal Way)", "url": "https://www.federalwaymirror.com/2025/11/27/heart-of-federal-way-revealed-in-response-to-free-pantry/",
     "reason": "A pantry in front of a private home, known only from a news story. Individuals' homes are not rows. Not added."},
    {"name": "Round 21: Rainier Beach Action Coalition free farm stand (98118)", "url": "https://rbcoalition.org/",
     "reason": "Retried: RBAC's own donation page says the farm stand is not operating in 2026. Closed for now; not added."},
    {"name": "Round 21: McMicken Heights church mini pantry (SeaTac)", "url": "https://mapping.littlefreepantry.org/pantry/1791",
     "reason": "Retried: no church or organization page describes a pantry in McMicken Heights; only the Little Free Pantry map (a listing site, discovery only) shows a pantry box nearby with no operator. Not added."},
    {"name": "Round 21: Kent First Baptist free pantry", "url": "https://www.facebook.com/",
     "reason": "Retried: known only from Facebook posts and 211 listings, no page of its own. Not added."},
    {"name": "Round 21: Tilth Alliance Rainier Beach farm stand (98118)", "url": "https://tilthalliance.org/",
     "reason": "Seasonal: the 2026 season ran June 18 to September 24 and is over. Not added now; recheck when the 2027 season is posted."},
    {"name": "Round 21: Yakima Valley Farm Workers Clinic, Granger Family Medicine (98932)", "url": "https://www.yvfwc.com/locations/granger-family-medicine-clinic/",
     "reason": "Its own page lists no gynecology, dental or immunizations, so no service tags were added to this clinic. (The Toppenish and Wapato clinics were tagged from their own pages.)"},
    {"name": "Round 22: pharmacist-prescribed birth control (retry)", "url": "https://doh.wa.gov/you-and-your-family/sexual-and-reproductive-health/birth-control",
     "reason": "Retried. Washington pharmacists may prescribe only under a collaborative drug therapy agreement (WAC 246-945-350), but no current DOH or Pharmacy Commission page lists which pharmacies do, the Commission FAQ link now returns 404, and Fred Meyer's former birth control service page no longer exists. No pharmacy or chain page that says it prescribes birth control in Washington was found. Not added."},
    {"name": "Round 22: DOH Naloxone Finder sites left out", "url": "https://doh.wa.gov/you-and-your-family/drug-user-health/naloxone-finder",
     "reason": "Of the finder's sites within 10 miles of 98118, 98003 and 98948, left out: Yakamart (Yakama Nation business) and Yakama Nation Public Community Health (tribal: add only from the tribe's own page), Project Nightlight (no street address), Steam Works (adult venue). The Little Free Failure of Capitalism box is added from its own page instead."},
    {"name": "Round 22: Federal Way baby supplies (Multi-Service Center Baby Cupboard, Wellspring Baby Boutique)", "url": "https://mschelps.org/resource_categories/food/",
     "reason": "Known only from 211 listings; MSC's own food pages describe the Redondo Heights food bank (already in) and no baby cupboard, and Wellspring's baby boutique page returns 404. Not added; 98003 still has no baby supplies site within 10 miles."},
    {"name": "Round 22: Federal Way Community Center warming center", "url": "https://www.federalwaywa.gov/page/federal-way-community-center-warming-center-open-during-daytime-hours",
     "reason": "The city's notice is from January 2025 and covers one cold spell. Not added; the KCRHA severe weather hotline row covers current activations in King County."},
    {"name": "Round 22: Heritage University VITA free tax help (Toppenish)", "url": "https://heritage.edu/events/category/about-us-feed/list/",
     "reason": "Only past seasons (2019-2024, and March 2026 sessions without a stated campus) are on Heritage's own pages; nothing yet for the 2027 season. Not added; recheck in January."},
    {"name": "Round 22: Ethiopian Community in Seattle languages (Isaac's question)", "url": "https://ecseattle.org/social-services/",
     "reason": "ECS's own pages name no service languages (they say the work matters for people with limited English proficiency). Our row lists no languages, so we do not claim Amharic; consistent with Unite Us listing English only."},
    {"name": "Round 22: period products, formula, fathers' groups near the focus ZIPs", "url": "https://www.parenttrust.org/conscious-fathering",
     "reason": "No organization page found offering free period products or formula near 98003 or 98948 (Raising Girls says it plans to expand to Federal Way; Freedom Kits of Yakima only makes kits). Parent Trust Conscious Fathering is a hospital-based class with no location or schedule on its page; WA State Fathers Network is for dads of children with special needs. Not added."},
    {"name": "Round 22: KCRHA severe weather shelter hotline (King County)", "url": "https://kcrha.org/severe-weather/",
     "reason": "Checked and true, but the hotline runs only during severe weather activations, and as a year-round row it outranked the King County Emergency Family Shelter Intake line for a family needing shelter (benchmark case AMB-25). Left out until the recommender can tell seasonal lines apart."},
    {"name": "Round 23: Multi-Service Center Baby Cupboard (Federal Way, 98003)", "url": "https://mschelps.org/resource_categories/food/",
     "reason": "Retry of the round 22 Federal Way baby supplies lead. MSC's own food page lists its food bank market, Basic Food help, Food Bridge, home delivery and weekend meals, but no diapers, formula or baby cupboard; the baby cupboard appears only on King County's 211-based directory, which we do not use. Not added; 98003 baby supplies stays empty."},
    {"name": "Round 23: winter warming centers 2026-27 (Seattle, Federal Way, Yakima County)", "url": "https://www.federalwaywa.gov/page/federal-way-community-center-warming-center-open-during-daytime-hours",
     "reason": "No current 2026-27 notice found on an official page: Federal Way's warming center notices are from earlier winters; Seattle's severe weather page did not load; Westside Neighbors (West Seattle) says it closed temporarily in June 2026. Yakima County's 2026 winter page lists Yakima city sites (beyond 10 miles of Toppenish) and the Yakama Nation Iniitnu't shelter (tribal, from the county's list, not the tribe's own page; no shelter addresses). Activation-only lines are not added as year-round rows (see the round 22 KCRHA entry)."},
    {"name": "Round 23: cribs and formula", "url": "https://safestartnw.org/class/safe-sleep-101/",
     "reason": "Cribs: Safe Start's portable crib program is already in the data (round 22 row). Formula: WIC covers it; no organization page found offering free formula near 98003 or 98948. Nothing new added."},
    {"name": "Round 23: Bank On certified accounts and Bank On Seattle-King County", "url": "https://joinbankon.org/accounts/",
     "reason": "joinbankon.org lists certified low-cost checking accounts by state (Washington included), but these are bank products, not a local service, and no tag fits them. The Bank On Seattle-King County site timed out to our fetcher and did not load in a browser. Not added."},
    {"name": "Round 23: ICCFS Fathers In Transition (Renton)", "url": "https://www.iccfs.org/about-9-7",
     "reason": "For homeless, justice-involved African American fathers, funded by a federal recovery (SLFRF) award with no current date on the page, and its only contact is a named coordinator's email. Not added; ICCFS's Father Engagement Training and Parents as Teachers were added from their own pages."},
    {"name": "Round 23: Working Families Tax Credit partners beyond PIM Savvy", "url": "https://workingfamiliescredit.wa.gov/node/208",
     "reason": "DOR's partner list for King County also names United Way of King County (already in the data) and Making A Difference Foundation (Tacoma address, no King County site on the list); no Yakima County partner is listed. DOR field offices are already rows. Heritage University VITA (Toppenish) has no 2027-season page yet (round 22)."},
    {"name": "Round 24 audit: NPPES registry-only birthing-center NPIs (National Birth Centers, Private Healthcare Facilities, Edge Medical Services, Community Birth Group)", "url": "https://npiregistry.cms.hhs.gov/api-page",
     "reason": "24 rows removed (see curated/audit_overrides.csv). No own website found; each name is registered at many unrelated WA addresses, often another practice's office, with a shared toll-free or out-of-state number, and several NPIs date from late 2025. They look like billing registrations, not places a family can be referred to."},
    {"name": "Round 24 audit: Columbia Birth Center at 424 S Washington St, Kennewick (NPPES)", "url": "https://www.birthcenters.org/find-a-birth-center/columbia-birth-center",
     "reason": "Moved to 948 Stevens Dr, Richland in 2022; the old Kennewick NPPES record was removed and the Richland record kept."},
    {"name": "Round 24 audit: Skokomish Tribal Council (NPPES)", "url": "",
     "reason": "Tribal program from a federal registry, not the tribe's own page, so the row was removed (rule of 2026-12-06 allows it only from the tribe's own page)."},
    {"name": "Round 24 audit: DSHS domestic violence program list refresh", "url": "https://www.domesticviolenceinforeferral.org/domestic-violence-programs",
     "reason": "The live DSHS list no longer names Atlantic Street Center, New Beginnings, Somali Family Safety Task Force or Interim Community Development Association as DV programs, so those 4 rows left with the refresh (ADWAS was renamed, not dropped). The refresh brought in API Chaya, Refugee Women's Alliance, Multi-Communities, Consejo and the Salvation Army DV programs from the same official list."},
    {"name": "Round 26 audit: Recovery Center at EvergreenHealth Monroe (SAMHSA)", "url": "https://www.evergreenhealth.com/health-services/recovery-center-evergreenhealth-monroe",
     "reason": "EvergreenHealth's own page (read in a browser on 2026-12-06; the site blocks our fetcher) says it has closed "
               "Recovery Center operations at the Monroe facility and ended detox and residential treatment; only a virtual "
               "outpatient program remains. The in-person row is removed (curated/audit_overrides.csv)."},
    {"name": "Round 27 audit: tribal rows not confirmed on the tribe's own page (10)", "url": "",
     "reason": "Not listed on the tribe's own public page (tribal rule, PR 73); removed per Isaac 2026-12-06 (decision relayed by the coordinator). Rows: Makah Tribe-Neah Bay; Quinault Indian Nation-Queets; Quinault Indian Nation-Aberdeen; Quinault Indian Nation-Taholah; Lummi Tribal Health Center; Yakama Nation-White Swan; Quileute Tribe Health Center-Hoh River; SPIPA-Nisqually Indian-Olympia; SPIPA-Shoalwater Bay-Tokeland; Lower Elwha Klallam Tribe-Port Angeles."},
    {"name": "Round 29 audit: tribal Head Start rows not confirmed on the tribe's own page (5)", "url": "",
     "reason": "Not listed on the tribe's own public page (tribal rule, PR 73); removed per the coordinator's round 29 brief, applying Isaac's 2026-12-06 decision on the tribal WIC rows. Rows (federal Head Start locator): MMC Makah Head Start (makah.com names no Head Start program); Colville Confederated Tribes Omak Head Start, Nespelem Head Start, Inchelium Head Start, Keller Early Head Start (colvilletribes.com lists Head Start in its menu, but the page gives no sites or Head Start phone)."},
    {"name": "Round 30 audit: Swinomish Tribal ECEAP, 17275 Reservation Road, La Conner (DCYF ECEAP list)", "url": "https://www.swinomish-nsn.gov/education",
     "reason": "Not confirmed on the tribe's own public page (tribal rule, PR 73); removed per the coordinator's round 30 brief. swinomish-nsn.gov (read in Chrome; it refuses our fetcher, robots.txt allows) describes a Toddler and Preschool program serving members, but names no ECEAP, site address or phone; a site search for ECEAP finds nothing."},
]
