# WA local services database: what's in it

As of 2026-12-05. Counted from `data/services/out/services.json` on `main` (build of 2026-12-05 06:51 UTC) and on the open PR 29 branch (community and disability matching).

**The database holds 4,584 services from 22 official sources, covering all 39 Washington counties.** PR 29 adds 42 hand-checked disability and community rows, for 4,626.

## Key points

- **About half is child care.** 2,361 rows (52%) are DCYF licensed child care centers and ECEAP preschools. Without them, the database has 2,223 services.
- **King has 1,296 services (28% of the total) and Yakima has 256.** Garfield has the fewest, at 12.
- **Contact details are strong, access details are thin.** 96% of the non-child-care services have a phone. Only 183 services have real opening hours, 219 have eligibility rules quoted from the organization's page, and 140 list a language.
- **Every quoted fact checks out.** All 763 quotes were found word for word on the organization's live page.

## Services by client need

![Services by client need](figures/needs.png)

A service can meet several needs, so the bars add up to more than the total. Needs are counted with the same rules the recommender uses (`data/services/recommend.py`). 671 rows meet none of these needs directly: 469 ECEAP and 174 Head Start preschools (ages 3 to 5, kept for families with older children) and 28 curated rows.

## Services by county

![Services by county](figures/counties.png)

Counts include services sited in the county plus those whose service area names it. 12 statewide lines (21 with PR 29) serve every county on top of this.

- **King (1,296):** 703 child care centers, 125 health center sites, 100 ECEAP, 87 birth center, midwife and doula organizations, 53 curated rows, 41 Head Start, 40 WIC clinics, 38 First Steps providers, 29 Seattle food banks. Weakest needs: transportation (2), emotional support (3, or 6 with PR 29), utilities (6).
- **Yakima (256):** 86 child care centers, 38 health center sites, 23 ECEAP, 22 Head Start, 15 curated rows, 12 WIC clinics, 12 rural health clinics, 8 First Steps providers. Weakest needs: emotional support (statewide lines only), transportation (1), utilities (2), money (3), safety (6).

**County gaps** (no service sited in or serving the county, statewide lines aside), with PR 29 merged:

| Need | Counties with none |
|---|---|
| Money (cash help) | Adams, Columbia, Douglas, Garfield, San Juan, Wahkiakum |
| Emotional support | Lincoln, Yakima (15 counties before PR 29) |
| Pregnancy and parenting support | Lincoln (Columbia and Garfield too before PR 29) |
| Child care | Garfield |
| Time off work, phone and internet | One statewide line each, no local services |

## Languages and community fit

![Languages and community fit](figures/fit.png)

These fields are filled only from a source dataset or a verbatim quote on the organization's own page, never guessed from a name or location.

- **Languages:** 140 services (3%) list any language. 63 of these are SAMHSA treatment programs and 40 are HRSA health centers. King has 34, Yakima 6. PR 29 adds 7 (six Parent to Parent programs in Spanish, one in ASL).
- **LGBTQ+ affirming (28):** 23 are HealthPoint clinic sites; the others are Gay City, Ingersoll Gender Center, Lavender Rights Project, Rainbow Center (Pierce) and a Postpartum Support International online group. 26 are in King.
- **Culturally specific (17, 18 with PR 29):** 13 are in King, for example El Centro de la Raza, Seattle Indian Center, Consejo, Filipino Community of Seattle, Ethiopian Community in Seattle and Afghan Health Initiative. None are in Yakima.
- **Tribal:** no tribal-run rows by design. Tribal programs stay link-level only (data sovereignty). 27 American Indian and Alaska Native Head Start centers come in through the federal locator.

## Sources and how records are checked

![Rows by source](figures/sources.png)

All 22 sources are official publishers or the organization's own page. Each passed the project's check (official, current, reusable, says what we claim) before import. Full details are in [`data/services/SOURCES.md`](../../data/services/SOURCES.md).

- **Excluded:** WA 211 (its terms forbid reuse). 48 other sources were rejected with reasons (61 with PR 29). Planned Parenthood is pending because its site blocks automated reads.
- **Build checks:** any row with an error (outside WA, unknown county, no way to contact, duplicate) is dropped. The latest build dropped none.
- **Quote checks:** hours, fees, who is served, eligibility rules, ID rules, languages and identity fit are stored as claims with a verbatim quote and URL. A script fetches each page and confirms the quote appears word for word. On main: 763 claims, all found, covering 415 services. With PR 29: 975 claims, all found, covering 456 services.

## How complete the records are

![Field completeness](figures/completeness.png)

The child care file has addresses but no phones or hours, so the chart uses the 2,223 services that are not child care or preschool. The build shows 626 rows with hours, but 443 of those are HRSA's "40 hours/week" figure, not opening times, so 183 is the real count. No service has transit access filled yet, and navigator feedback stays empty in the published build.

## Known gaps

- **Stale WIC data:** all 207 WIC clinics come from a DOH layer last edited in September 2024. Confirm a clinic before sending someone.
- **No Planned Parenthood sites** (source pending).
- **Access details are missing for most services:** hours, walk-in or appointment, ID rules, waitlist, transit.
- **Identity and language fit is concentrated in King.** Yakima has no culturally specific service and 6 with a language.
- **876 same-address pairs** across sources are flagged but not merged, since they are often different services in one building (WIC inside a health center).
- **Self-reported or directory-level rows:** NPPES (295) is self-reported by providers. Domestic violence, sexual assault and ride broker rows have no street address by design.

## Merging another catalog (e.g. the 44-resource King/Yakima list)

New one-off organizations go in `data/services/curated/services.csv`, one row per site, with its own source URL and checked date. Each fact beyond name and contact (hours, eligibility, languages, fit) needs a verbatim quote in `data/services/evidence/characteristics.jsonl`. Check each row against the 1,296 King and 256 Yakima services already here for duplicates, and against the project's source check.

## Regenerate

From the repo root:

```bash
git worktree add /tmp/wt29 origin/claude/community-match-1796455439   # PR 29 branch
python3 summaries/services-database/make_data.py data/services/out/services.json \
    /tmp/wt29/data/services/out/services.json . /tmp/wt29 summaries/services-database/data
pip install matplotlib
python3 summaries/services-database/make_figures.py
```

The text above was written from these counts by hand. Update it if the numbers in `data/` change.
