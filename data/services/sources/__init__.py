"""Source registry. Add a new source module here (order = build order)."""

ORDER = [
    "hrsa_health_centers",
    "samhsa_findtreatment",
    "headstart_locator",
    "doh_wic_clinics",
    "dcyf_child_care",
    "dcyf_eceap",
    "nppes_perinatal",
    "commerce_coordinated_entry",
    "hca_nemt_brokers",
    "planned_parenthood_wa",
    "seattle_food_committee",
    "curated",
]

# Sources we checked and did NOT use. Keep this list so nobody re-adds them by accident.
REJECTED = [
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
     "reason": "Street outreach for unhoused neighbors with no public site or phone (personal Gmail contact) and no "
               "update date. The North Beacon Hill community fridge is listed instead."},
    {"name": "Crisis Connections 'Emergency Services Brochure: Seattle Food Resources' (quarterly PDF, by weekday)",
     "url": "https://crisisconnections.org/wp-content/uploads/2026/04/ESB-Seattle-Food-Services_Q2_2026_DESKTOP-PRINT.pdf",
     "reason": "Current (Q2 2026) and useful, but Crisis Connections runs King County 2-1-1 and the brochure gives no "
               "source or reuse terms, so it may be 211-derived. Link out for navigators; do not import."},
    {"name": "PantryMap (UW research map of community fridges and micro-pantries)", "url": "https://www.pantrymap.org/map",
     "reason": "Official and current (UW researchers, KUOW May 2026), but no export, API or reuse terms, and many "
               "micro-pantries sit at private homes; it also lists a site on the Port Madison Reservation (tribal, link-only). "
               "Link out for navigators. To import, ask the UW team for a data agreement and drop home-hosted sites."},
    {"name": "Little Free Pantries (thelittlefreepantries.org)", "url": "https://www.thelittlefreepantries.org",
     "reason": "Site says it is no longer actively maintained; many hosts are private homes. Not listed."},
    {"name": "City Fruit, Harvest Against Hunger, UW Farm, Tilth Alliance", "url": "https://www.cityfruit.org",
     "reason": "Nonprofit food-system groups that supply food banks, farmers or paid CSAs/farm stands; none lists a free "
               "direct service for families with a place and time. Not service locations."},
    {"name": "Mary's Place family shelter; Open Arms Perinatal Services", "url": "https://www.marysplacewa.org/",
     "reason": "Pending: both sites refused automated reads on 2026-12-04, so the facts could not be checked."},
    {"name": "WA Diaper Program 2026-2027 grantees (Commerce)", "url": "https://www.commerce.wa.gov/",
     "reason": "Pending: the Commerce page gives names and links only. Add each grantee from its own site; "
               "Port Gamble S'Klallam Tribe stays link-only (tribal data sovereignty)."},
    {"name": "WA DOH Health Care Provider Credential Data (data.wa.gov qxh8-f4bd)", "url": "https://data.wa.gov/d/qxh8-f4bd",
     "reason": "Individual licensees (names, credential status), not service locations. Privacy risk, little value."},
]
