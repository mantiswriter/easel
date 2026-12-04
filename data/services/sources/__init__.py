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
    {"name": "Northwest Harvest / Food Lifeline find-food maps", "url": "https://www.northwestharvest.org/",
     "reason": "Nonprofit maps; reuse terms not verified. Pending; link out only."},
    {"name": "WA DOH Health Care Provider Credential Data (data.wa.gov qxh8-f4bd)", "url": "https://data.wa.gov/d/qxh8-f4bd",
     "reason": "Individual licensees (names, credential status), not service locations. Privacy risk, little value."},
]
