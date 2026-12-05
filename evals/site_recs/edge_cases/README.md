# Edge-case profiles for site recommendations

295 synthetic profiles (fictional people) that check the recommender on edge cases and county coverage:
the 9 smallest or most rural counties, unsheltered vs housed, a 16-year-old, a veteran, pregnancy loss,
private vs Apple Health insurance, a child with a disability, LGBTQ+ affirming care required, a Dari speaker,
substance use, no needs asked, already on Basic Food, twins with paid leave.
EDGE-26 to 50 add one profile in each of the other 18 counties (so all 39 are covered) and more edge cases: a family
shelter resident, a Vietnamese speaker, an unsheltered 17-year-old, a high-income person asking for food, six needs at
once, phone and internet only, an employee eligible for paid leave, and an undocumented person needing coverage.

```
python3 evals/site_recs/edge_cases/run.py
```

Runs engine_v3 and `data/services/recommend.py` on each profile and writes `intake.csv`, `recs.json` and
`RESULTS.md`. Exits 1 if any check fails.

`python3 evals/site_recs/edge_cases/cases_md.py` then writes `CASES.md`: one section per profile with its purpose,
the intake answers in plain words, a sample intake quote (SYNTHETIC, written by the script from the profile's fields
only), the checks, and our current top 3.

EDGE-51 to 100 move the spread closer to real users: 15 in King (Rainier Valley, Tukwila, Auburn, Kent, Renton, Bellevue,
Kirkland, Lake City, Shoreline, Enumclaw, Vashon, Des Moines, White Center, Central District, Capitol Hill), 6 Pierce,
5 Snohomish, 3 Spokane, 3 Clark, 2 each in Thurston, Kitsap, Yakima and Whatcom, Benton and Franklin, and 8 other
counties; 27 postpartum, 19 pregnant, 3 not sure, 1 pregnancy loss; 16 languages (Somali, Tigrinya, Marshallese,
Amharic, Chinese, Korean, Mam, ASL, Tagalog, Russian, Ukrainian, Arabic, Mixteco, Punjabi, Pashto, Spanish);
uninsured, not sure, TRICARE and private with the infant on Apple Health; doubled up, hotel or motel, shelter and
declined housing; undocumented, DACA, recent green card, refugee, parole and declined immigration; multiple jobs,
students, self-employed with and without paid leave opt-in; a 17-year-old on her own, ages 40+, twins and triplets,
high-risk pregnancy, recovery, partner violence with women-only staff, LGBTQ+ preferred and required, halal and
kosher diets; and profiles with five needs, none asked but positive screens, or mostly declined answers.

EDGE-101 to 107 test the optional `community` question (ranking only): someone who chose a community should get
a pick whose own page names it (`expect.community`), and anyone who skipped it must never get the community bonus.
EDGE-105 (Latino safety near Kent) passes since round 7 (Consejo).

EDGE-108 to 132 test the optional `disability` question and disability services across 20 counties: autistic (4,
all preferring text), Deaf or hard of hearing (4, one DeafBlind), blind or low vision (2), physical or mobility (3),
intellectual or developmental (2), mental health (3), brain injury, chronic illness (2), parents of a child with a
disability (4), someone who declined the question (no disability service may appear) and one who asked for nothing.
`expect.dis_match` needs a pick that serves that kind of disability. Known gaps: no service run for autistic adults
outside King, Pierce and Clark (and none near Capitol Hill, Spokane, Wenatchee or Pullman).

EDGE-133 to 142 (round 5) cover the gaps filled that round: diapers in Island, Kittitas and Mason; Deaf and hard of
hearing people in Kennewick and Spokane (DSHS Office of the Deaf and Hard of Hearing regional offices); NAMI mental
health groups in Yakima and Walla Walla; a Mixteco speaker in Mount Vernon (CCS Farmworker Center); an autistic parent
in Vancouver (NAMI SW WA Autism Support Group); a Spanish speaker in Wenatchee (PREPARES). Counties still without a
checked diaper source: Asotin, Columbia, Garfield, Grays Harbor, Pacific, San Juan, Wahkiakum.

EDGE-143 to 170 (round 6) cover the new needs in several counties: meeting other parents (Olympia, Burien in Spanish,
Port Angeles, Pasco, rural Ilwaco), caregiver support (Moses Lake, Colville, Friday Harbor, Spokane), pet food (Tacoma,
Spokane, Bellingham), jobs (Kelso without Basic Food, Omak, Seattle on Basic Food), GED (Aberdeen), money strain and tax
credit help (Yakima, Port Angeles), a renter facing eviction (Vancouver), Kaiser home problems (no heat in Colville, mold
in Aberdeen, lead in Rainier Valley, no smoke alarm in Kent: a known gap), rides for daily needs (Aberdeen, Walla Walla,
Colville), and autistic or IDD adults (Spokane, Leavenworth). EDGE-109 (autistic, Spokane) is no longer a gap.

EDGE-171 to 193 (round 7) cover the new health and paperwork needs (prescriptions, quitting tobacco, birth control in
Olympia and Ellensburg, ABCD dental in Seattle and Wenatchee, vaccines, child support, an ID for someone without a steady
place, baby supplies, pregnancy loss), city and fire district smoke alarm programs (Lakewood, Yakima, and Eatonville, which
no program reaches, so no alarm program may appear), lead in Lake Stevens, pet food in Vancouver and Bremerton, home
repair in Kent and Tacoma, rides in Omak and Davenport, parenting support in Friday Harbor and DVR jobs in Clarkston.

EDGE-194 to 206 (round 8) cover counseling in ASL (SOUND, Tukwila), showers and laundry for someone without a steady
place in Seattle (and none for someone housed: those sites are homeless-only), diabetes classes in Yakima in Spanish,
PCAP for a parent who used alcohol or drugs (Tumwater, Spokane) and never without substance use, immigration legal help
(Burien, Walla Walla), a computer and internet, pet food in Olympia, insulin costs on a job plan (the state $35 cap)
and a free birth certificate for someone without a steady place. EDGE-64 (ASL, Central District) passes since round 8.
Still known gaps: smoke alarms in Kent (EDGE-165), autistic adults near Capitol Hill, Wenatchee and Pullman, and the
Dari, Marshallese, Mam, Tagalog, Arabic, Mixteco (Yakima), Punjabi and Pashto language checks.

EDGE-207 to 218 (round 9) ask for food in rural towns that had no food site of their own before this round: Raymond,
Republic, Davenport, Goldendale, Port Townsend, Friday Harbor, Cathlamet, Omak, Waterville and Newport (most with no
car), plus Spanish with diapers in Ellensburg (FISH, translators sometimes) and a halal diet in Mount Vernon. Each must
get a pick that hands out food. Many new food rows have no map point, so their distance is approximate.

EDGE-219 to 233 (round 10) cover three ZIP codes: Rainier Valley 98118 (Somali and Eritrean community picks, dental,
reduced bus fare, a computer, Vietnamese food), Federal Way 98003 (food with no car, Korean citizenship help, a
Ukrainian parolee, a Pacific Islander family, rent help) and Toppenish 98948 (Spanish food, GED, free bus, housing, and
prenatal care, which has no site within 18 miles). Since round 10 a site for a broader group (East African, communities
of color) gets a smaller bonus than one for the exact community chosen, so it no longer pushes out a site in the
person's language; EDGE-56 now checks for a Chinese-speaking pick instead of a broad "families of color" group.

- Per-profile checks are in `personas_src.py` (`expect`): needs that must be met (or met directly), tags and
  programs that must not appear, and fit or language a pick must have.
- General rules run on every pick: travel limit, never tribal or migrant Head Start, survivor services only with
  a safety need, treatment only with substance use, no school-based clinics, veteran-only and homelessness-only
  sites only for those people.
- `known_gap` marks a check we expect to miss because the county has no such site yet. It is reported, not failed.
  When a data round fills the gap, remove it from `known_gap` so the check guards it.
- Warnings (same organization twice, an asked need met only by a hotline) are listed but don't fail.

## Scoring with the benchmark rubric

```
python3 evals/site_recs/edge_cases/score_ours.py   # after run.py
```

Scores our top 3 on all profiles with the rubric from `evals/benchmark_unite_us/score.py` and writes `scores.csv`
and `SCORES.md`. Access, language, contact, eligibility-shown and source are computed the same way. Need match and
eligibility were rater judgments in the benchmark; here they are rule-based proxies (an upper bound). There is no
Unite Us column: its terms of service forbid collecting its listings without written consent, so the run stopped
before any search.

EDGE-234 to 241 (round 11) check the gap-table fills: CHAS dental in Spokane, Community Health Center dental in Everett, Pierce County eviction prevention in Tacoma, the Clark and Kitsap housing lines, Intercity Transit and the Olympia utility voucher, the Opportunity Council rent line in Bellingham, and a Puyallup heating-bill case where eviction rent help must not be the answer.

EDGE-242 to 247 (Emerald City guide batch) check King County additions: Queen Anne Helpline and Shoreline Community Care rent help only for their own ZIPs (a Kent renter must not get them), Seattle Parks showers in Rainier Valley, Community Living Connections caregiver support and free clothing in Ballard. EDGE-196 now accepts public showers open to all.

EDGE-248 to 254 (round 12) check new coverage: YMCA free showers in Tacoma, Women's Hearth in Spokane, the Olympia Union Gospel Mission no-fee dental clinic, the Giving Closet in Vancouver, Providence diabetes education in Spokane, Salvation Army White Center rent help for a 98106 renter (its own ZIP list), and the Phinney Hot Meal Program for food.

EDGE-255 to 262 (round 13) check new coverage: a Seattle Children's car seat check in Bellevue, the Lynnwood Hygiene Center, a library hotspot in Spokane Valley, WIC breast pumps in East Wenatchee, DOL offices for a state ID in Kent and Clarkston, the Tacoma child support office, and Friends of the Carpenter showers in Vancouver.

EDGE-263 to 267 (round 14) check new coverage: Sea Mar WIC breast pumps in Tacoma and Battle Ground, a Seattle library hotspot, Sea Mar diabetes education in Everett, and the PSI Black Moms Connect group for a Black mother in Spokane who names her community. The autistic-parent profiles (EDGE-108, 126, 130) and the Garfield child care profile (EDGE-01) are no longer known gaps.

EDGE-268 to 272 (round 15) check new coverage: free child vaccines in Everett and Tacoma, an ICHS clinic pharmacy for an uninsured Vietnamese speaker in Rainier Valley, the Spokane Fire smoke alarm program, and a free congregation dinner near Queen Anne.

EDGE-273 to 276 (round 16) check utility bill help in Everett, Spokane (Avista) and Vancouver (Clark Public Utilities past-due plan), and low-cost dental care in Olympia.

EDGE-277 to 280 (round 17) check help paying for medicines in Spokane and Vancouver (uninsured), a toddler's shots in Spokane, and free tax filing in Tacoma.


EDGE-281 to 286 (round 18) check medicines for an uninsured mother in Olympia, a car seat check in Lacey, recovery help offered only when substance use is named (Spokane) and never otherwise (Seattle), and free recreation offered only when someone asks to meet people (Tacoma).
