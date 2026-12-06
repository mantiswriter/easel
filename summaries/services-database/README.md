# WA local services database: what's in it

As of 2026-12-06. Counted from `data/services/out/services.json` on `main` (build of 2026-12-06 07:10 UTC, after the data audit, rounds 24 to 33), the quote file `data/services/evidence/characteristics.jsonl` and the ratings table `data/services/ratings/`.

**The database holds 3,746 services from 21 official sources, covering all 39 Washington counties, and the recommender can match them to 36 client needs.**

## Key points

- **Private child care is out; preschools are a small share.** Since 2026-12-05 the database lists only free or public child care programs (Head Start, ECEAP, subsidy help, referral lines), so the 1,892 DCYF licensed centers are gone. 468 rows (12%) are ECEAP preschools. Without them, the database has 3,278 services.
- **King has 871 services (23% of the total) and Yakima has 230.** Garfield has the fewest, at 20.
- **Every quoted fact checks out.** All 5,084 quotes were found word for word on the organization's own page, covering 1,567 services.
- **The audit checked rows against each organization's own site.** 1,047 rows now link to the organization's page for that site; see [`data/services/AUDIT_SUMMARY.md`](../../data/services/AUDIT_SUMMARY.md).
- **Access details are still thin.** 91% of services have a phone, but only 582 have real opening hours, 269 have eligibility rules quoted from the organization, and 180 list a language.
- **441 health center sites carry official HRSA ratings** (quality badges and first-trimester prenatal start).
- **The newest needs are thin.** Time off work has only a statewide line, and quitting tobacco, phone and internet, diabetes, car seats and money strain have 8 or fewer services each.

## Services by client need

![Services by client need](figures/needs.png)

A service can meet several needs, so the bars add up to more than the total. Needs are counted with the same rules the recommender uses (`data/services/recommend.py`). 62 rows meet none of the 36 needs directly.

**County gaps** (no local service sited in or serving the county; statewide lines aside):

| Need | Counties with none |
|---|---|
| Child care | Garfield |
| Pregnancy and parenting support, emotional support | Lincoln |
| Utilities | Klickitat, Skamania |
| Jobs, school and training | Adams, Columbia, Douglas, Garfield, Lincoln, Skamania, Whitman |
| Money (cash help) | Adams, Columbia, Douglas, Franklin, Garfield, Lincoln, San Juan, Wahkiakum |
| Substance use support | 9 counties |
| Family planning, getting an ID | 11 counties |
| Dental care | 18 counties |
| Social connection | 23 counties |
| Pet care | 27 counties |
| Child support | 28 counties |
| Hygiene, breast pump | 30 counties |
| Clothing and household | 31 counties |
| Vaccines | 32 counties |
| Prescriptions | 33 counties |
| Car seat, diabetes | 34 counties |
| Money strain, phone and internet | 36 counties |
| Quitting tobacco | 38 counties |
| Time off work | Statewide lines only |

Food, housing, health coverage, child health, baby supplies, safety, transportation, disability support, legal help, caregiver support and home repair have a local service in every county.

## Services by county

![Services by county](figures/counties.png)

Counts include services sited in the county plus those whose service area names it. 159 statewide rows serve every county on top of this.

- **King (871):** 342 hand-curated rows, 125 health center sites, 100 ECEAP, 76 birth center, midwife and doula organizations, 41 Head Start, 40 WIC clinics, 38 First Steps providers, 29 Seattle food banks.
- **Yakima (230):** 77 hand-curated rows, 38 health center sites, 23 ECEAP, 22 Head Start, 12 rural health clinics, 11 WIC clinics, 9 treatment programs.

## Languages and community fit

![Languages and community fit](figures/fit.png)

These fields are filled only from a source dataset or a verbatim quote on the organization's own page, never guessed from a name or location.

- **Languages:** 180 services list a language. Most come from hand-curated rows (68), SAMHSA treatment programs (63) and HRSA health centers (41). King has 51, Yakima 12.
- **Disability-specific:** 143 services say which disabilities they serve.
- **LGBTQ+ affirming:** 29. **Culturally specific:** 34 (25 serve King, 1 serves Yakima).
- **Tribal:** a tribal program is a row only when the tribe's own public page lists it, quoting who it serves (rounds 27 to 30 removed rows that failed this).

## Quality ratings

![Quality ratings](figures/ratings.png)

A separate table (`data/services/ratings/`, 880 rows) joins official ratings to services by id: HRSA quality badges for 441 health center sites and HRSA's share of prenatal patients who started care in the first trimester for 439 sites. The Early Achievers child care ratings no longer match any row, since private child care centers were removed. No review text from Google, Yelp or similar sites is stored.

## Sources and how records are checked

![Rows by source](figures/sources.png)

All 21 sources are official publishers or the organization's own page. Each passed the project's check (official, current, reusable, says what we claim) before import. The hand-curated file has 1,277 rows, each with its own source URL. Full details are in [`data/services/SOURCES.md`](../../data/services/SOURCES.md).

- **Excluded:** 216 sources or leads were rejected or are pending, each with its reason, including WA 211 (its terms forbid reuse) and Planned Parenthood's center list (pending; its site blocks automated reads; 29 Planned Parenthood rows come from hand-checked curated entries instead).
- **Build checks:** any row with an error (outside WA, unknown county, no way to contact, duplicate) is dropped. The latest build dropped none.
- **Quote checks:** hours, fees, who is served, eligibility rules, ID rules, languages and identity fit are stored as claims with a verbatim quote and URL, and a script confirms each quote appears word for word.
- **Recommender tests:** 306 synthetic edge-case profiles all pass (`evals/site_recs/edge_cases/`).

## How complete the records are

![Field completeness](figures/completeness.png)

The chart uses the 3,278 services that are not ECEAP preschools. The build shows 1,025 rows with hours, but 443 of those are HRSA's "hours per week" figure, not opening times, so 582 is the real count.

## Known gaps

- **Stale WIC data:** all 198 WIC clinics come from a DOH layer dated July 2024. Confirm a clinic before sending someone.
- **Planned Parenthood's own center list is still pending**; its 29 rows are hand-checked curated entries.
- **The newest needs** (prescriptions, dental, vaccines, car seats, breast pumps, hygiene, diabetes) mostly rely on one statewide line.
- **Access details are missing for most services:** hours, walk-in or appointment, ID rules, waitlist, transit.
- **798 possible duplicates** across sources are flagged but not merged, since they are often different services in one building (WIC inside a health center).

## Regenerate

From the repo root, on main:

```bash
python3 summaries/services-database/make_data.py      # writes data/*.json
pip install matplotlib
python3 summaries/services-database/make_figures.py   # writes figures/*.png
```

The text above was written from these counts by hand. Update it if the numbers in `data/` change.
