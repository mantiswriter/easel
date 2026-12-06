"""List every resource type (service tag) in the services database with counts statewide and near the focus ZIPs.

Usage (from the repo root): python3 summaries/resource-types/make_list.py
Writes summaries/resource-types/data.json and summaries/resource-types/README.md.
"""
import json, sys, re, collections as C
sys.path.insert(0, 'data/services')
import recommend as R
from lib.taxonomy import SERVICE_TAGS, RETIRED_TAGS
src = open('data/services/lib/taxonomy.py').read()
# category headings from comments
cat, cats = None, {}
for line in src[src.index('SERVICE_TAGS = {'):src.index('# Who operates')].splitlines():
    m = re.match(r'\s+# (.+)', line)
    if m: cat = m.group(1)
    m = re.match(r'\s+"(\w+)":', line)
    if m: cats[m.group(1)] = cat
d = json.load(open('data/services/out/services.json'))
P = R.Places(d, frozen=True)
ZIPS = {'98118': 'Rainier Valley', '98003': 'Federal Way', '98948': 'Toppenish'}
cent = {z: P.zip[z] for z in ZIPS}
MI10 = 16.0934
statewide = lambda s: 'statewide' in s['service_tags']
def near(s, z):
    if statewide(s): return False
    loc, _ = P.of_site(s)
    return loc is not None and R.km(loc, cent[z]) <= MI10
tot = C.Counter(); sw = C.Counter(); nz = {z: C.Counter() for z in ZIPS}
for s in d:
    for t in set(s['service_tags']):
        tot[t] += 1
        if statewide(s): sw[t] += 1
        for z in ZIPS:
            if near(s, z): nz[z][t] += 1
rows = []
for t in SERVICE_TAGS:
    rows.append(dict(tag=t, desc=SERVICE_TAGS[t], cat=cats.get(t), total=tot[t], statewide=sw[t], **{z: nz[z][t] for z in ZIPS}))
near_all = {z: sum(1 for s in d if near(s, z)) for z in ZIPS}
# needs -> tags
needs = []
for n in R.NEED_PROGRAMS:
    needs.append(dict(need=n, tags=sorted(R.NEED_TAGS.get(n, set())), programs=R.NEED_PROGRAMS[n]))
json.dump(dict(rows=rows, total=len(d), statewide=sum(1 for s in d if statewide(s)), near=near_all, needs=needs,
               retired=RETIRED_TAGS, unused=[t for t in SERVICE_TAGS if not tot[t]], unknown=[t for t in tot if t not in SERVICE_TAGS]),
          open('summaries/resource-types/data.json', 'w'), indent=1)


import subprocess
D = json.load(open('summaries/resource-types/data.json'))
G = [
 ("Health care", "health_center primary_care prenatal_care birth_center midwife doula lactation breast_pump family_planning pregnancy_testing dental_care immunization medication_help diabetes_education gender_affirming_care tobacco_quitline"),
 ("Mental health and substance use", "perinatal_mental_health mental_health peer_support pregnancy_loss_support deaf_mental_health substance_use_treatment opioid_treatment_program pregnant_postpartum_program pcap recovery_support naloxone"),
 ("Food", "wic_clinic food_bank meal_program community_fridge food_benefit"),
 ("Baby and household goods", "diaper_bank baby_supplies car_seat free_store hygiene_center mutual_aid"),
 ("Child care and early learning", "early_head_start head_start eceap migrant_seasonal_head_start aian_head_start child_care_referral child_care_subsidy"),
 ("Family support and connection", "parenting_support resource_navigation social_connection caregiver_support disability_services pet_care"),
 ("Housing and a safe home", "coordinated_entry emergency_shelter rent_utility_help tenant_rights energy_assistance weatherization home_repair lead_hazard smoke_alarm"),
 ("Safety, legal help and documents", "domestic_violence sexual_assault legal_aid immigration_legal id_documents child_support"),
 ("Money, work and school", "benefits_office paid_leave tax_prep financial_counseling employment_services bfet adult_education"),
 ("Getting around and staying connected", "nemt_broker transit_fare_help rides_general phone_internet_help internet_device"),
 ("Other", "statewide"),
]
rows = {r['tag']: r for r in D['rows']}
seen = [t for _, ts in G for t in ts.split()]
assert sorted(seen) == sorted(rows), set(rows) ^ set(seen)
NAMES = {'bfet': 'Basic Food job training (BFET)', 'pcap': 'Parent-Child Assistance Program (PCAP)', 'eceap': 'ECEAP state preschool',
         'nemt_broker': 'Apple Health ride broker', 'aian_head_start': 'Tribal Head Start (AI/AN)', 'wic_clinic': 'WIC clinic',
         'id_documents': 'ID documents', 'deaf_mental_health': 'Deaf mental health', 'health_center': 'Community health center',
         'early_head_start': 'Early Head Start', 'head_start': 'Head Start', 'migrant_seasonal_head_start': 'Migrant and Seasonal Head Start',
         'statewide': 'Statewide service', 'tobacco_quitline': 'Quit tobacco line', 'coordinated_entry': 'Housing entry point',
         'internet_device': 'Low-cost devices or internet', 'phone_internet_help': 'Phone or internet discount', 'free_store': 'Free store',
         'pregnant_postpartum_program': 'Program for pregnant or postpartum people', 'rides_general': 'Rides for daily needs',
         'rent_utility_help': 'Rent or utility help', 'tax_prep': 'Free tax help', 'naloxone': 'Naloxone (Narcan)',
         'gender_affirming_care': 'Gender-affirming care', 'child_care_subsidy': 'Child care subsidy help', 'child_care_referral': 'Child care referral line',
         'benefits_office': 'DSHS benefits office', 'paid_leave': 'Paid family leave', 'mutual_aid': 'Mutual aid group', 'hygiene_center': 'Showers and hygiene'}
Z = [('98118', 'Rainier Valley'), ('98003', 'Federal Way'), ('98948', 'Toppenish')]
sha = subprocess.check_output(['git', 'rev-parse', '--short', 'origin/main']).decode().strip()
o = []
o.append("# Resource types in the services database\n")
o.append(f"As of 2026-12-06, counted from `data/services/out/services.json` on `main` (commit {sha}, after data audit round 33, PR 84). "
         "Regenerate with `python3 summaries/resource-types/make_list.py`.\n")
o.append(f"The database holds **{D['total']:,} services**, each tagged with one or more of **{len(rows)} resource types** in "
         f"{len(G) - 1} groups. {D['statewide']} of them are statewide services, mostly phone or online.\n")
o.append("Each type below has its code (as in `data/services/lib/taxonomy.py`), what it means, how many services carry it, "
         "how many of those are statewide, and how many have a site within 10 miles of the center of each focus ZIP: "
         f"98118 Rainier Valley ({D['near']['98118']} services in all), 98003 Federal Way ({D['near']['98003']}) and "
         f"98948 Toppenish ({D['near']['98948']}). Statewide services are not counted in the ZIP columns but serve all three. "
         "A service can have several types, so the counts add up to more than the total.\n")
o.append("Distances are straight-line from the ZIP's center to the site (or to its ZIP or city center when the site has no exact "
         "location), so a count near the 10-mile edge is approximate.\n")
o.append("## Contents\n")
for g, _ in G:
    o.append(f"- [{g}](#{g.lower().replace(',', '').replace(' ', '-')})")
o.append("- [Left out on purpose](#left-out-on-purpose)")
o.append("- [How types map to client needs](#how-types-map-to-client-needs)\n")
for g, ts in G:
    o.append(f"## {g}\n")
    o.append("| Type | Code | What it means | Services | Statewide | 98118 | 98003 | 98948 |")
    o.append("|---|---|---|---:|---:|---:|---:|---:|")
    for t in sorted(ts.split(), key=lambda t: -rows[t]['total']):
        r = rows[t]
        name = NAMES.get(t, t.replace('_', ' ').capitalize())
        o.append(f"| {name} | `{t}` | {r['desc']} | {r['total']} | {r['statewide']} | {r['98118']} | {r['98003']} | {r['98948']} |")
    o.append("")
o.append("## Left out on purpose\n")
o.append("These kinds of resources are not in the database, by team decision (see `DECISIONS.md` and `docs/data-sources.md`):\n")
o.append("- **Private child care centers and preschools.** All 1,892 DCYF licensed child care centers were removed on 2026-12-05, and the "
         "`child_care_center` and `infant_care` types are retired. Child care needs are met by Early Head Start, Head Start, ECEAP, "
         "the Child Care Aware referral line and Working Connections subsidy help.")
o.append("- **Free theatre, dance, arts and recreation.** Removed on 2026-12-05 (`free_recreation` is retired). The YMCA of Greater "
         "Seattle financial assistance row was kept, as social connection.")
o.append("- **Crisis pregnancy centers** and groups meeting at them: left out pending a team decision.")
o.append("- **Tribal programs:** rows only from the tribe's own public page, quoting who they serve (rule changed 2026-12-06 from link-level only). State and other lists of tribal programs are discovery only.")
o.append("- **Individual providers** (solo midwives or doulas registered as individuals, often at home addresses).")
o.append("- **WA 211 and directories licensed from it** (terms forbid reuse), and copied reviews from Google, Yelp or Reddit.")
o.append("- **Recovery meetings** are listed only as helplines and meeting finders, never as individual meetings.\n")
o.append("## How types map to client needs\n")
o.append(f"The recommender (`data/services/recommend.py`) matches services to {len(D['needs'])} client needs. "
         "A need is met by services with one of its types, or by sites tied to an eligible program.\n")
o.append("| Need | Met by types | Or by programs |")
o.append("|---|---|---|")
for n in D['needs']:
    o.append(f"| {n['need'].replace('_', ' ').capitalize().replace('Id documents', 'ID documents').replace('Childcare', 'Child care')} | {', '.join('`'+t+'`' for t in n['tags']) or '—'} | {', '.join(n['programs']) or '—'} |")
open('summaries/resource-types/README.md', 'w').write("\n".join(o) + "\n")
print("wrote summaries/resource-types/README.md")
