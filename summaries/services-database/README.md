# WA local services database: what's in it

As of 2026-12-05. Counted from `data/services/out/services.json` on `main` (build of 2026-12-05 19:27 UTC, after resource rounds 5 to 8), the quote file `data/services/evidence/characteristics.jsonl` and the ratings table `data/services/ratings/`.

**The database holds 5,151 services from 22 official sources, covering all 39 Washington counties, and the recommender can match them to 35 client needs.**

## Key points

- **Child care is still the biggest block, but under half.** 2,361 rows (46%) are DCYF licensed child care centers and ECEAP preschools. Without them, the database has 2,790 services.
- **King has 1,438 services (28% of the total) and Yakima has 295.** Garfield has the fewest, at 19.
- **Every quoted fact checks out.** All 2,791 quotes (up from 763) were found word for word on the organization's own page, covering 945 services.
- **Access details are still thin.** 92% of non-child-care services have a phone, but only 281 have real opening hours, 250 have eligibility rules quoted from the organization, and 168 list a language.
- **1,988 services now carry an official quality rating** (DCYF Early Achievers for child care; HRSA quality badges and first-trimester prenatal start for health centers).
- **The newest needs are thin.** 9 of the 35 needs have only a statewide line (for example prescriptions, car seats, breast pumps, vaccines), and dental, hygiene and diabetes have 1 or 2 local services.

## Services by client need

![Services by client need](figures/needs.png)

A service can meet several needs, so the bars add up to more than the total. Needs are counted with the same rules the recommender uses (`data/services/recommend.py`). 655 rows meet none of the 35 needs directly, mostly ECEAP and Head Start preschools (ages 3 to 5, kept for families with older children).

**County gaps** (no local service sited in or serving the county; statewide lines aside):

| Need | Counties with none |
|---|---|
| Child care | Garfield |
| Pregnancy and parenting support, emotional support | Lincoln |
| Utilities | Klickitat, Skamania |
| Jobs, school and training | Adams, Columbia, Douglas, Garfield, Lincoln, Skamania, Whitman |
| Money (cash help) | Adams, Columbia, Douglas, Franklin, Garfield, Lincoln, San Juan, Wahkiakum |
| Family planning | 12 counties |
| Social connection | 24 counties |
| Pet care | 27 counties |
| Clothing and household | 34 counties |
| Dental care | 36 counties |
| Money strain, hygiene, diabetes | 38 counties |
| Phone and internet, time off work, prescriptions, getting an ID, quitting tobacco, vaccines, child support, car seat, breast pump | Statewide lines only |

Food, housing, health coverage, child health, baby supplies, safety, transportation, disability support, legal help, caregiver support and home repair now have a local service in every county.

## Services by county

![Services by county](figures/counties.png)

Counts include services sited in the county plus those whose service area names it. 123 statewide rows serve every county on top of this.

- **King (1,438):** 703 child care centers, 195 hand-curated rows, 125 health center sites, 100 ECEAP, 87 birth center, midwife and doula organizations, 41 Head Start, 40 WIC clinics, 38 First Steps providers.
- **Yakima (295):** 86 child care centers, 52 hand-curated rows, 38 health center sites, 23 ECEAP, 22 Head Start, 12 WIC clinics, 12 rural health clinics.

## Languages and community fit

![Languages and community fit](figures/fit.png)

These fields are filled only from a source dataset or a verbatim quote on the organization's own page, never guessed from a name or location.

- **Languages:** 168 services list a language. Most come from SAMHSA treatment programs (63), hand-curated rows (58) and HRSA health centers (40). King has 46, Yakima 10.
- **Disability-specific:** 140 services say which disabilities they serve.
- **LGBTQ+ affirming:** 29. **Culturally specific:** 26 (20 serve King, 1 serves Yakima).
- **Tribal:** since 2026-12-06 a tribal program can be a row, but only from the tribe's own public page, quoting who it serves. None has been added yet.

## Quality ratings

![Quality ratings](figures/ratings.png)

A separate table (`data/services/ratings/`, 2,427 rows) joins official ratings to services by id: DCYF Early Achievers levels for 1,547 child care centers, HRSA quality badges for 441 health center sites, and HRSA's share of prenatal patients who started care in the first trimester for 439 sites. No review text from Google, Yelp or similar sites is stored.

## Sources and how records are checked

![Rows by source](figures/sources.png)

All 22 sources are official publishers or the organization's own page. Each passed the project's check (official, current, reusable, says what we claim) before import. The hand-curated file has grown to 739 rows, each with its own source URL. Full details are in [`data/services/SOURCES.md`](../../data/services/SOURCES.md).

- **Excluded:** 105 sources were rejected or are pending, each with its reason, including WA 211 (its terms forbid reuse) and Planned Parenthood (pending; its site blocks automated reads).
- **Build checks:** any row with an error (outside WA, unknown county, no way to contact, duplicate) is dropped. The latest build dropped none.
- **Quote checks:** hours, fees, who is served, eligibility rules, ID rules, languages and identity fit are stored as claims with a verbatim quote and URL, and a script confirms each quote appears word for word.
- **Recommender tests:** 206 synthetic edge-case profiles all pass (`evals/site_recs/edge_cases/`).

## How complete the records are

![Field completeness](figures/completeness.png)

The child care file has addresses but no phones or hours, so the chart uses the 2,790 services that are not child care or preschool. The build shows 724 rows with hours, but 443 of those are HRSA's "hours per week" figure, not opening times, so 281 is the real count.

## Known gaps

- **Stale WIC data:** all 207 WIC clinics come from a DOH layer dated July 2024. Confirm a clinic before sending someone.
- **No Planned Parenthood sites** (source pending).
- **The newest needs** (prescriptions, dental, vaccines, car seats, breast pumps, hygiene, diabetes) mostly rely on one statewide line.
- **Access details are missing for most services:** hours, walk-in or appointment, ID rules, waitlist, transit.
- **978 possible duplicates** across sources are flagged but not merged, since they are often different services in one building (WIC inside a health center).

## Regenerate

From the repo root, on main:

```bash
python3 summaries/services-database/make_data.py      # writes data/*.json
pip install matplotlib
python3 summaries/services-database/make_figures.py   # writes figures/*.png
```

The text above was written from these counts by hand. Update it if the numbers in `data/` change.
