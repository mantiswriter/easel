# Data sources and the data-check rule

## The rule (project instruction, applies to everyone)

**Check every source before it goes into the repo.** A source passes only if it is:

1. **Official**: published by the organization that runs the program or service (or a government agency that
   lists it), not a re-list, aggregator or directory built from someone else's data.
2. **Current**: dated, or clearly live, recently enough to trust (we flag data over a year old as a warning;
   curated rows older than 180 days need a re-check).
3. **Publicly usable under its terms**: read the terms of use / robots.txt. "Facts only, attributed, linked" is
   our default use. If the terms forbid scraping, reuse or redistribution, it fails.
4. **Says what we claim**: the page or file actually supports each value we store (name, address, phone, hours,
   eligibility, language, fit).

Commit only what passes, with a source list. Record what fails, with the reason, so nobody re-checks it. The
step-by-step recipe is `.claude/skills/data-check/SKILL.md`.

## Where the source lists are

| What | List |
|---|---|
| Program rules (the 19 engine programs) | `evals/persona_experiment/v2/SOURCES_RUN2.md`, `v3/SOURCES_RUN3.md`; PR 5 added `data/SOURCES.md`, `data/VERIFICATION.md` and `data/reference/wa_income_limits.json` |
| Services database (every source, its checks, and every rejection) | `data/services/SOURCES.md`, generated from `data/services/sources/*.py` (`SOURCE`) and `REJECTED` in `sources/__init__.py` |
| Quote-backed facts from org websites | `data/services/evidence/characteristics.jsonl` (each with verbatim quote + URL) |
| Benchmark sources | `evals/benchmark_unite_us/README.md` § Sources |

## Services database sources that passed (summary)

Federal: HRSA health center sites, SAMHSA FindTreatment.gov (pregnant/postpartum programs), Head Start locator,
NPPES (birth centers, midwife/doula/lactation **organizations**), CMS rural health clinics.
State: DOH WIC clinics (stale, flagged), DCYF ECEAP (data.wa.gov; licensed child care centers removed 2026-12-05, see DECISIONS), Commerce coordinated entry and
LIHEAP, HCA ride brokers and First Steps MSS/ICM providers, DCYF Strengthening Families, DOH CYSHCN coordinators,
WSDA food lead agencies, DSHS Community Services Offices, DSHS domestic violence programs, Washington Courts sexual
assault programs list, statewide lines (paid leave, Lifeline).
Other: WSCAP community action agencies, Seattle Food Committee, and ~170 hand-curated nonprofit, mutual aid, food
bank, diaper bank, perinatal support and transit fare rows, each checked on the organization's own page.
Planned Parenthood is **pending** (their site blocked the builder).

## Notable rejections and why

### WA 211 (and anything built from it)
- **wa211.org**: its [Policies and Disclaimers](https://wa211.org/policies/) page allows personal, non-commercial
  use only, bans any tool that will "extract, copy… replicate, scrape" the data, and says you "may not publish,
  distribute, extract, reuse or reproduce" its content. Fails rule 3, however collected (browser included).
- **DOH Public Health Programs and Resources search (pprs.doh.wa.gov) and ccwa.doh.wa.gov**: licensed from 211
  (listings share 211 record ids). Out, not even for discovery.
- **Crisis Connections food brochure**: Crisis Connections runs King County 2-1-1; no source or terms stated. Link only.
- Legitimate routes if the team wants 211 data: ask WA 211 (contact page or 877-211-9274) or the
  National 211 Data Platform agreement. Linking clients to wa211.org is always fine.

### Emerald City Resource Guide (Real Change)
Current (8th ed., June 2026) and useful, but it publishes no reuse terms and Real Change has said King County 2-1-1
helped identify its listings, so a bulk import could carry 211 data. We used it **only to discover organizations**,
then added each from its own website (17 orgs at first, more later). To import it directly, ask Real Change.

### Others (full list in `data/services/SOURCES.md` § Rejected or pending)
- Northwest Harvest food map: terms forbid scraping and republishing. Link only.
- PantryMap (UW) and Little Free Pantries: no reuse terms / unmaintained; many hosts are private homes.
- Instagram-only mutual aid groups: no own site, personal contacts. Not listed.
- DCYF child care contact phone: tied to a named person, may be personal. Not used.
- DOH provider credential data: individuals, privacy risk.
- Google / Yelp / Reddit reviews: terms forbid storing them; we keep search links only. Google ratings and reviews are
  shown live through the Places API (place IDs only stored, `data/services/places/`); nothing from Google is saved.

## Privacy rules for data

- Organizations and public sites only. No personal names, emails or personal phones.
- NPPES individuals (NPI-1) excluded unless `NPPES_INCLUDE_INDIVIDUALS=1`, and that output must not be committed
  without a team decision.
- Tribal programs (2026-12-06): a row only from the tribe's own public page, quoting who it serves (members only or
  open to all), nothing beyond that page. State and other lists of tribal programs (DSHS outstations, the DSHS DV
  directory's tribal category, AOC sexual assault programs) are discovery only, so those filters stay.
- Confidential DV shelter locations are never listed (city and phone only).
- Referrals with real people never go in git. `referrals.py` accepts only synthetic `SYN...` ids.

## Pending team decisions about sources (see `status.md`)
- **Crisis pregnancy centers** (faith-based pregnancy aid, and support groups that meet at one): left out pending a
  team decision. Leads are recorded in `SOURCES.md` (Pregnancy Aid of Snohomish County; a Walla Walla group at
  Birthright).
- **Organizations registered under a private person's name** (about 6 NPPES organization rows, e.g. a solo
  midwife's practice): keep or filter for privacy.
