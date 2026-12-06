# WA local services database (Lane D)

An open, rebuildable directory of Washington service locations (clinics, WIC, Early Head Start,
free child care programs (no private centers), housing entry points, ride brokers, perinatal support, nonprofit food banks, family
planning centers, help lines and Seattle mutual aid sites) linked to our program IDs, so a
result can say "here's where to go." Built only from sources whose terms allow reuse.
**WA 211 data is not used** (its terms, and those of the DOH directory licensed from it, forbid reuse);
linking people to wa211.org is fine.

See [`SOURCES.md`](SOURCES.md) for every source, its checks, and what we rejected.

## Run it

Python 3.8+ and the standard library only. From the repo root:

```bash
python3 data/services/build.py --fetch            # download all sources, then build (needs internet to .gov hosts)
python3 data/services/build.py                    # rebuild from the cached downloads in data/services/raw/
python3 data/services/build.py --fetch --only doh_wic_clinics,headstart_locator
python3 -m unittest discover -s data/services/tests   # tests run on fixtures, no network
```

`--fetch` must run somewhere that can reach the sources (a laptop works; some cloud sandboxes block
`.wa.gov` and `.hhs.gov`). A failed source is reported and the rest still build. Add `--strict` in CI
to exit non-zero on any fetch failure or rejected record.

## Outputs (`data/services/out/`)

| File | What |
|---|---|
| `services.sqlite` | Tables `services`, `service_tags`, `service_programs`, `service_areas`, `sources`, `build_issues`, `possible_duplicates`, `tags`, `counties`, `build_info`; view `services_for_county` |
| `services.json` | All records in the common schema |
| `services.csv` | Same, flattened (lists joined with `;`, `programs` as `program_id:relation`) |
| `build_report.json` | Counts per source/program/tag, issue counts, fetch errors |

Handy queries:

```sql
-- Everything for a client in Yakima County (sited there, serving it, or statewide)
SELECT name, address, city, phone FROM services_for_county WHERE for_county = 'Yakima';

-- Where to go for WIC in King County
SELECT s.name, s.address, s.city, s.phone FROM services s
JOIN service_programs p ON p.service_id = s.id
WHERE p.program_id = 'wic' AND s.county = 'King';
```

## Record schema

Defined in [`lib/schema.py`](lib/schema.py): `id, name, org, sector, service_tags[], programs[{program_id, relation}],
address, city, state, zip, county, county_inferred, service_area[], lat, lon, phone, email, url, languages[], hours,
eligibility_notes, attributes{}, modality[], fit_tags[], culturally_specific_for[], access_mode, cost, id_required,
transit_access, waitlist_status, accepts_apple_health, access_basis, review_links{}, community_feedback, source_id, source_name, source_publisher, source_record_id, source_url, retrieved_at, source_updated_at, license`.

- `service_tags` come from [`lib/taxonomy.py`](lib/taxonomy.py); `programs[].program_id` are the engine's
  program keys (same list as the persona experiment). `relation` says how the place relates to the program
  (`delivers`, `enrollment_help`, `ask_about_subsidy`, `refers`).
- County-wide or phone-only services (ride brokers, warm lines) have no address and use `service_area`.
- `email` (optional, round 24) is an organization mailbox only (`info@`, `intake@`, `vita@`...), set by an evidence
  claim whose quote on the org's own page contains it. A named person's address is refused by the evidence check
  and by validation (`is_org_mailbox` in `lib/common.py`).
- `sector` is `nonprofit`, `mutual_aid`, `government` or `tribal` (see `SECTORS` in `lib/taxonomy.py`).
  It is null for rows from government directories (HRSA, Head Start, DCYF, ...), because those lists mix
  public, nonprofit and private operators. Tribal programs are rows only from the tribe's own public page, quoting who they serve (see DECISIONS.md, 2026-12-06).
- Mutual aid rows are curated from each group's own site and kept only when there is a public site, a
  public meeting place or fridge, and some sign the group is still active. Groups reachable only by a
  personal account or DM are not listed.
- **Access and fit fields are filled only from a source or a cited program rule, never guessed**
  ([`lib/enrich.py`](lib/enrich.py) lists each rule; `access_basis` says which one applied):
  - `modality`: `in_person` when the source gives a street address, `phone` for HCA ride brokers and phone lines.
  - `cost`: `sliding_scale` for HRSA health centers (HRSA compliance manual ch. 9) and `free` for Head Start
    (45 CFR 1302.18). Curated rows use what their page says.
  - `accepts_apple_health = yes` when FindTreatment.gov lists Medicaid.
  - `fit_tags` (`lgbtq_affirming`, `culturally_specific`, `faith_based`) only when the organization says so
    itself. A church hosting a fridge is not `faith_based`.
  - `transit_access` stays blank until a transit dataset is joined. `waitlist_status` is set only for LIHEAP rows
    (agency page says intake is closed) and curated rows whose own page states a waitlist.
- Curated food banks outside Seattle (Snohomish, Pierce, Spokane, Clark, Whatcom, Thurston) cite each food bank's
  own site. Yakima food banks cite Yakima County's public list (yakimacounty.us/3101/Food-Banks) and keep `sector`
  blank, as for other government-directory rows.
  - `build_report.json` → `field_coverage` shows how many rows have each field.
- `review_links` holds Google Maps, Yelp and Reddit search links built from the name and city, so a
  navigator can read public reviews there. We store links only: Google's Places policies forbid caching
  anything but the place ID, Yelp's allow 24 hours at most, and Reddit posts belong to their authors.
- `community_feedback` comes from the **referrals** log ([`lib/referrals.py`](lib/referrals.py)): who was sent
  where, status (`sent`, `contacted`, `waitlisted`, `enrolled`, `dropped`), next check date, outcome, and a
  navigator's feedback note. `build.py --referrals <csv>` loads it into the `referrals` table (and the
  `service_referral_stats` view) and copies the latest notes into `community_feedback`. Only synthetic
  `person_id`s (`SYN...`) are accepted; real referrals live in the app's protected store, never in git. The
  published build passes no referrals file, so `community_feedback` stays empty.
- `county` is filled from ZIP when a source lacks it (`county_inferred = true`).

## Recommendations

[`recommend.py`](recommend.py) ranks the top 3 nearby sites for a person from the engine's program results.
See [`evals/site_recs/README.md`](../../evals/site_recs/README.md) for the scoring rules and the run 3 results.

`build.py --reuse-out` rebuilds on a machine without the raw downloads: sources with no raw cache reuse their
rows from the previous `out/services.json`, and derived fields are recomputed.

## Validation (every build)

Records with an **error** are dropped and listed in `build_report.json` and the `build_issues` table:
missing required field, not WA (state, ZIP not 98xxx/99xxx, or coordinates outside WA), unknown county/tag/
program, no way to contact, duplicate id or duplicate row within a source.
**Warnings** keep the record: no coordinates, no county, download older than 30 days (curated rows: 180),
source's own update date older than a year (the DOH WIC layer trips this today).
Known source quirks are handled in the modules, so the build has no errors (2026-12-05): FindTreatment.gov has two Triumph sites sharing one P.O. box (the id now includes the
site name); NPPES lists two birth centers under two NPIs each (merged into one row, `attributes.other_npis`).
Same-address records from different sources go to `possible_duplicates` and are **not** merged, since they
are usually different services in one building (e.g. WIC inside a health center).

## Add a source

1. Check it first (project rule): official publisher, current, terms allow reuse, and it says what we claim.
   If it fails, add it to `REJECTED` in `sources/__init__.py` with the reason.
2. Copy a module in `sources/` (e.g. `doh_wic_clinics.py`). Fill in `SOURCE` (publisher, URL, license,
   terms note, currency, what you checked, status), `fetch()` (download to `raw/` with `save_raw`), and
   `normalize()` (return `make_record(...)` rows). Don't cache or output personal names or emails.
3. Add new tags to `lib/taxonomy.py`, add the module name to `ORDER` in `sources/__init__.py`.
4. Put a few real sample rows in `tests/fixtures/<source_id>/` (with a `.meta.json`), add a test, run the
   tests, then `--fetch --only <source_id>` and look at `build_report.json`.
5. Rebuild without `--only` so `SOURCES.md` is regenerated, and commit `out/` + `SOURCES.md`.

One-off organizations (statewide lines) go in [`curated/services.csv`](curated/services.csv) with their own
`source_url` and `checked_on` date.

Hand-recorded tables from official pages that have no download live in [`manual/`](manual/), one CSV per source:
`commerce_liheap.csv` (energy bill help, one agency office per row, all 39 counties), `dshs_cso.csv` (51 DSHS
Community Services Offices with hours) and `statewide_lines.csv` (paid leave and Lifeline lines). Each row says
where its phone came from; re-check them each October when the heating season opens.

Statewide and county lists added 2026-12-05:
`hca_first_steps_mss` (HCA First Steps MSS/ICM provider directory, 132 providers in 27 counties; modality from
each provider's service settings, Apple Health from the program rule), `dcyf_strengthening_families`
(DCYF home visiting and community-based prevention programs, transcribed from DCYF's PDF into
[`curated/dcyf_strengthening_families.csv`](curated/dcyf_strengthening_families.csv); tribal rows left out),
`wsda_efap_leads` (WSDA's county lead agencies for state food assistance, 38 counties) and `wscap_caa`
(community action agencies by county from WSCAP, all 39 counties). Transit fare help (ORCA LIFT, zero-fare systems,
free youth fares) uses the tag `transit_fare_help`, which meets the `transportation` need.

Gap-fill pass (2026-12-05), county gaps found in the need-by-county grid:
- `dshs_dv_programs`: DSHS Domestic Violence Information & Referral directory (62 programs, all 39 counties; tribal
  programs left out; no street addresses). The site's robots.txt asks for 10 s between requests, and `fetch` waits that long.
- `aoc_csap`: community sexual assault programs, transcribed from the Washington Courts Sexual Violence Bench Guide
  appendix (2024) into [`curated/aoc_csap.csv`](curated/aoc_csap.csv); 44 programs, all 39 counties.
- `cms_rhc`: CMS Rural Health Clinic Enrollments (111 WA clinics, `primary_care`). The file has no county, so the
  county comes from the Census ZCTA-county file only when 90% of the ZIP's land is in one county; otherwise the
  county is blank and the service area lists each county holding 10% or more.
- Curated rows: diaper banks and depots (Clallam, Jefferson, Clark, Whatcom, Skagit, Walla Walla), perinatal
  support groups (Benton-Franklin Health District, Baby Blues Connection, Perinatal Support Washington calendar
  groups in Lewis, Kittitas, Okanogan and Jefferson) and Pullman food banks.
- Evidence claims may now add a `service_tags` value the organization states on its own site (one tag per claim).
  Community action agencies use it for rent help and emergency shelter; their own hosts are in
  [`evidence/org_sites.csv`](evidence/org_sites.csv) because their rows link to the WSCAP list page.

Resources round 3 (2026-12-05):
- `doh_cyshcn`: DOH's Children and Youth with Special Health Care Needs coordinator list (DOH 970-141, November 2026),
  transcribed into [`curated/doh_cyshcn.csv`](curated/doh_cyshcn.csv); 34 health department programs covering 36
  counties, linked to the `cyshcn` program. Coordinator names and emails are not kept; Adams, Cowlitz and Lewis say they
  are not providing CYSHCN services and are left out.
- Curated rows: transit fare help in 9 more counties (fare-free systems and income-based reduced fares), Bremerton
  Foodline (Kitsap food and diapers), PSI's online Queer & Trans Parent Support Group (`lgbtq_affirming` from PSI's own
  page) and World Relief Western Washington's immigration legal team (Dari and Pashto).
- `recommend.py`: rent and utility help no longer meets `housing` for someone in a shelter or with no steady place.

Sites that exist only to deliver one program (First Steps MSS/ICM providers, Nurse-Family Partnership teams) are left out when the
person is not eligible for it, and a phone or online service limited to other counties is not offered.

In `recommend.py`, `TAG_NEEDS` limits these sites to the need they really serve (a LIHEAP agency meets
`utilities`, not `housing`; Lifeline meets `phone_internet`, not `utilities`), and a benefits office is not offered
for a program the person already receives (`current_benefits`).

## Privacy

Only organizations and public sites. DCYF/ECEAP contact names and emails are dropped at download time.
NPPES individual providers (solo doulas/midwives, often home addresses) are excluded unless
`NPPES_INCLUDE_INDIVIDUALS=1`, and that output should not be committed without a team decision.
