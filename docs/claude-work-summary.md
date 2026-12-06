# What Claude built for the hackathon (Dec 4 to 6, 2026)

A plain-language summary of the work Isaac's Claude sessions did on this repo over the three days, written for the
team (first for Meagan). Every number below links to the file it comes from. If a number here and its source ever
disagree, the source wins.

**As of:** 2026-12-06, `main` after PR 84. Re-checked for this page: the 306 edge-case profiles, 90 services
database tests and 23 demo tests all pass on that commit.

**Caveat on every result:** all people in this repo are synthetic (ids start with `SYN`). The benchmark was run and
scored by Claude, not a blind human rater (see [results.md](results.md), "Caveats").

The writeup the team submitted is [`docs/submission/Easel_Brown_Team1.pdf`](submission/Easel_Brown_Team1.pdf) (added in PR 88).

## In one paragraph

We built a Washington perinatal benefits navigator for clinicians and social workers. A navigator records a visit,
Claude drafts the intake form with a quote from the conversation for every answer, the navigator confirms it, and a
**deterministic rules engine** (no AI at decision time) screens the person for **19 programs**, saying "eligible
now", "eligible later (from this date)", "likely fit", "missing info" and so on, each with the official source behind
the rule. It then recommends the **top 3 nearby places** to go from a checked database of **3,746 WA services in all
39 counties**, and writes a dated follow-up plan for the navigator.

## What got built

**What "programs" means here.** A *program* is a benefit with its own eligibility rules that a person applies or enrolls in, such as Apple Health or WIC. The rules engine checks a person against each program's official rules. A *service* (or *site*) is a place that delivers help, such as a WIC clinic or a food bank: the database's 3,746 services are where to go, and they are ranked, not screened. The engine screens these 19 programs (from `PROGRAMS` in `engine_v3.py`):

| Program | Kind |
|---|---|
| Apple Health for pregnancy and after pregnancy (Medicaid) | government |
| Apple Health for Kids (the baby and other children) | government |
| Apple Health Family Planning Only (birth control coverage) | government |
| WIC (food and nutrition for pregnant people, babies, young children) | government |
| Basic Food (SNAP) | government |
| Paid Family and Medical Leave | government |
| First Steps (maternity support and infant case management) | government |
| Pregnant Women Assistance (cash) | government |
| TANF / WorkFirst (cash) | government |
| Lifeline (phone and internet discount) | government |
| LIHEAP (help with energy bills) | government, limited funds |
| Early Head Start (expectant families and children 0 to 3) | government, limited slots |
| Working Connections Child Care (child care subsidy) | government |
| Apple Health rides to medical appointments (NEMT) | government |
| Housing help through county coordinated entry | government, waitlist |
| Children with Special Health Care Needs coordinators | government |
| Nurse-Family Partnership (nurse home visits) | nonprofit |
| Perinatal Support Washington (perinatal mental health) | nonprofit |
| WA Diaper Program distributors | nonprofit, state-funded |

| Piece | What it does | Where |
|---|---|---|
| Rules engine | Screens the 19 programs listed above. Every result carries rule ids and a cited source | [`engine_v3.py`](../evals/persona_experiment/v3/engine_v3.py), sources in [`data/SOURCES.md`](../data/SOURCES.md) (PR 5) |
| Intake survey (v3) | Needs-first ("What would you like help with?"), skip logic, "why we ask" and "prefer not to say" on every question, about grade 3 reading level. Matched to the team's intake form in PRs 40 and 41 | [`intake-fields.md`](intake-fields.md), printable [intake form PDF](../summaries/intake-form/intake-form.pdf) (33 questions, PR 42) |
| WA services database | 3,746 places from sources that passed the data check, each row linked to its source, tagged with 79 resource types. No WA 211 data | [`data/services/`](../data/services/), [resource types](../summaries/resource-types/README.md), [database summary](../summaries/services-database/README.md) |
| Top-3 recommender | Ranks places by the needs the person asked for, eligibility, distance vs. their travel limit, language, fit and access burden. A place is excluded only when the engine says the person clearly can't use it, and the reason cites the rule | [`recommend.py`](../data/services/recommend.py) |
| Demo app | Visit transcript → drafted intake with verbatim quotes → navigator confirms → eligibility → top 3 places → follow-up plan. Shows live Google ratings where a place is matched (Meagan's PRs 48 and 59) | [`web/demo/`](../web/demo/README.md) (PR 14), run with `python3 web/demo/server.py` |
| Team onboarding | Docs hub, `CLAUDE.md` "where to look" table, and 7 Claude skills so any teammate's Claude can add a resource, rebuild the database, run evals or re-score the benchmark | [`docs/README.md`](README.md), [`.claude/skills/`](../.claude/skills/) (PR 26) |

## How we tested it

| Test | What it showed | Source |
|---|---|---|
| **Benchmark vs. Unite Us** (Kaiser's resource directory), 26 synthetic clinic visits | Our top 3 covered **98%** of the needs people asked for vs **83%** for a navigator picking from Unite Us, and only **1%** of our picks were things the person clearly can't use vs **41%** of Unite Us's first results. Core fit 8.22 vs 6.87 out of 10. Unite Us still wins on direct need match (88% vs 77%) and contact details. Improved over 7 versions (v1 core fit 7.42 → v7 8.22) | [results.md](results.md), [`evals/benchmark_unite_us/`](../evals/benchmark_unite_us/README.md) |
| **Persona experiments**, 3 runs of 100 synthetic people (5, then 14, then 18 programs) | "Eligible later" matters as much as "now"; income lines are cliffs ($100 a month changed results for 9 of 90); Basic Food's line is 200% FPL, not 130% (caught and fixed); families like the ones navigators described can act on 8.7 programs vs 5.5; needs change the order of results, never the answer | [`FINDINGS.md`](../evals/persona_experiment/FINDINGS.md) |
| **Edge-case profiles**, 306 synthetic people across all 39 counties | **306 pass, 0 fail**; 12 known data gaps (mostly languages no checked source lists staff for, such as Marshallese, Mam and Mixteco) and 17 warnings | [`edge_cases/RESULTS.md`](../evals/site_recs/edge_cases/RESULTS.md), re-run 2026-12-06 |
| **Transcript extraction tests**, 47 synthetic visit transcripts | Each has the answers Claude should pull out. `compare.html` scores a reply in a browser with nothing installed, and flags "made up" answers and quotes that aren't in the transcript | [`evals/transcript_tests/`](../evals/transcript_tests/README.md) (PR 30) |
| **Scoring rubric** | 7 dimensions, 0–2 each (need match, eligibility, access, language, contact, eligibility shown, source); the headline "core fit" leaves out the two that reward our own design | `RUBRIC.md` in the project files; code in [`score.py`](../evals/benchmark_unite_us/score.py) |

## Data: what went in and how it was checked

Every source passed the project's data check before it went in: **official** (from the publisher), **current**,
**publicly usable under its terms**, and **says what we claim**. The full list with each check is
[`data/services/SOURCES.md`](../data/services/SOURCES.md); the reasoning is in [data-sources.md](data-sources.md).

- **Rejected on purpose:** WA 211 data (its terms forbid reuse), copied Google/Yelp/Reddit reviews, private child
  care centers (1,892 removed in PR 52), individual providers' home addresses, and Unite Us data (evaluation only).
- **Resource rounds 1 to 23** (PRs 7 to 69) filled gaps by county and need: food (PR 46), DV and sexual assault
  programs in every county (PR 21), family planning clinics, dental, diapers, breast pumps, car seats, ID offices,
  recovery lines, mutual aid and more. Each round is logged in [`DECISIONS.md`](../DECISIONS.md).
- **Three focus ZIPs** were picked from Census ACS 2020–2024 data and our service counts: **98118** (Rainier Valley,
  best served), **98003** (Federal Way, the most births of the ZIPs checked but the fewest services in South King) and
  **98948** (Toppenish, the clearest rural gap). Rounds 10 and 20 to 23 searched these ZIPs exhaustively. Toppenish
  is still the thinnest: within 10 miles it had 62 services against 567 for 98118 and 338 for 98003 (as of PR 69,
  [resource types](../summaries/resource-types/README.md)).
- **Google ratings** (Meagan's work, PRs 48 and 59): only place IDs are stored; ratings and reviews are fetched live
  and never change ranking. 604 sites are matched (317 automatically, 287 confirmed by hand) in
  [`place_matches.csv`](../data/services/places/out/place_matches.csv). By focus ZIP, as of round 22: 98118 345 of
  468, 98003 245 of 301, 98948 33 of 47 ([status.md](status.md)).

### Quality audit (rounds 24 to 33, PRs 72 to 84)

On Dec 5 to 6 we stopped adding and checked what was already there, row by row, against each organization's own
website. Full table by source: [`AUDIT_SUMMARY.md`](../data/services/AUDIT_SUMMARY.md).

- **1,047 rows** now link to the organization's own page for that site.
- **47 phone numbers fixed** to a program or front-desk line shown on the organization's own page.
- **25 addresses withheld** for privacy (18 home-like NPPES addresses, 6 ECEAP providers listed under a person's
  name, 1 employment site at an emergency shelter).
- **43 rows removed** (16 under the tribal rule, 24 billing networks that aren't places to go, 1 closed, 1 moved,
  1 tribal registry row) and **12 true duplicates merged**.
- **Tribal programs** are now rows only when the tribe's own public page lists them, quoting who is served (PR 73).
  The tribal WIC, Head Start and ECEAP rows were each checked on the tribe's page; those not listed there were
  removed.
- "Not confirmed" never means removed: unknown stays blank, and blank never lowers a site's score.

## Other things made along the way

- **Results deck:** [`navigator_results_2026-12-05.pptx`](presentation/navigator_results_2026-12-05.pptx), 18 slides
  (benchmark v7, persona runs, limits). It predates the audit, so its database counts are older.
- **Summaries for non-engineers:** [services database](../summaries/services-database/README.md),
  [resource types](../summaries/resource-types/README.md) (sent to Meagan in issue 71),
  [variables](../summaries/variables/README.md) (with a crosswalk to the team's intake form) and the
  [intake form PDF](../summaries/intake-form/README.md).
- **Kaiser screener check** (PR 33): the intake covers the Kaiser screener's domains as ranking-only fields.
- **Competitor map and interview lessons:** [research.md](research.md).

## Who did what

Isaac's Claude sessions opened and merged 74 PRs. Teammates' merged PRs: Meagan (`megcbrown-kp219`) added Google place IDs
and live ratings (PRs 48 and 59) and reviewed the hand matches; Venkat (`UXVnkd`) added key-question nudges and the visit
summary to the demo (PR 43).

**Venkat (web demo, lane C).** Venkat reworked the demo, renamed Easel, on the branch `web/openai-extraction`
(two commits, no PR yet, so not on main). From his commit messages and the branch's
[`web/demo/README.md`](https://github.com/mantiswriter/eligibility-navigator/blob/web/openai-extraction/web/demo/README.md):

- **Navigator flow:** the top 3 places drive the next steps, the follow-up plan and the client message. More places,
  grouped by need, open on request, and the message to the client ticks the top 3 with the rest behind "Add more to
  the message".
- **Follow-up plan:** the top 3 follow-up questions, a prompt to offer to call a place with the client, and a
  preview of agent-made calls as a future direction.
- **Plain-language sources:** program cards say "Based on: HCA income standards, April 2026" with a link, not rule ids.
- **Community feedback:** shows the live Google ratings and reviews for places matched in Meagan's work (604 matched
  sites, never stored), plus a "Has reviews, fits priorities" filter.
- **Current data:** the header shows the data date and count ("Data: 3,746 services, updated Dec 5"), and the server
  restarts itself when the data or code changes (`--follow-main` pulls new data from main).
- **Polish:** the Easel logo, pronoun-neutral wording, and layout and mobile fixes.
- **Also on the branch:** an optional OpenAI model for the intake draft (same verbatim-quote check), Codespaces and
  Render hosting with an optional password, and the team's 6 EASEL synthetic test cases.

In his summary Venkat also says he brought ambient listening (the conversation captured during the visit) into the
discussion as a data source; `docs/research.md` records the product framing as Isaac's.

## What's still open

From [status.md](status.md) and the audit:

1. **A human blind re-score** of the benchmark (`evals/benchmark_unite_us/scoring_sheet.md`) before the numbers go
   outside the team. It has not been re-scored since the round 4 resources and the audit either (a v8 would).
2. **Team decisions:** crisis pregnancy centers, organizations registered under a person's own name, who owns the
   billed Google key, and findhelp as a second benchmark.
3. **Not built yet:** the LLM rule-extraction pipeline (lane A), `POST /eligibility` (lane B), and the production web
   UI (lane C). The demo runs on lane D prototypes.
4. **Live Claude extraction** in the demo is untested (needs an API key; `web/demo/live_check.py`).
5. **Data gaps:** hours for most rows (the official datasets publish none), staff languages, and PR 75 (cleanup of
   duplicate Google matches) is still open.
