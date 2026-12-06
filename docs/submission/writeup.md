---
title: "Washington Perinatal Benefits Navigator"
subtitle: "Women's health hackathon submission, December 6, 2026"
---

# 1. Problem and relevance

**User.** Care navigators (clinicians, social workers, community health workers) who sit with a pregnant or
postpartum person in Washington State and need to know what that person can get, and where to go.

**Need.** A pregnant or postpartum person may qualify for a dozen programs (Apple Health, WIC, Basic Food, paid
leave, home visiting, child care subsidy, housing help), each with its own income line, household count, timing
window and paperwork. Many get less than they qualify for: about half of WIC-eligible pregnant women in Washington
are not on WIC, and most Washington pregnancy-related deaths are judged preventable, nearly half of them 43 days to
a year after birth (A1). Navigators told us waitlists were the biggest barrier and follow-up was what they valued
most (A2).

**Baseline.** Resource directories list programs near a person but do not say whether *this* person qualifies, now
or later, or why. Our baseline is **Unite Us**, the directory behind Kaiser Permanente's public resource hub, which
the team knows from practice.

**Scope.** All 39 Washington counties, 19 benefit programs (benefits with their own eligibility rules, such as Apple Health, WIC, Basic Food and Paid Leave; full list in A0), and three focus ZIP codes for depth:
98118 (Rainier Valley, urban and multilingual), 98003 (Federal Way, many births and few services) and 98948
(Toppenish, rural, the clearest gap). All people in this work are synthetic.

# 2. Approach

**Workflow.** (1) A clinic visit is recorded. (2) Claude drafts the intake form from the transcript, with a verbatim
quote for every answer; any quote that is not an exact substring of the transcript is dropped. (3) The navigator
confirms or fixes each answer. (4) A **deterministic rules engine** screens 19 programs and returns *eligible now*,
*eligible later (from a date)*, *likely fit*, *missing info*, *needs review* or *not eligible*, each with rule ids
and the official source. (5) A deterministic recommender picks the **top 3 places** to go. (6) The tool writes a
dated follow-up plan (ask missing questions, file the paid leave claim 30 days before the due date, add the baby to
Apple Health, a 7-day "did they reach it?" call).

**Claude's role.** At run time Claude only drafts the intake (Claude Opus 5.5). It never decides eligibility or
ranks places. During the build, Claude sessions wrote the engine, collected and checked every data source, built
the database and demo, ran all evaluations and audited the data, with Isaac making each scope and policy call
(logged in `DECISIONS.md`).

**Data sources.** Every source passed a data check before use: official (from the publisher), current, publicly
usable under its terms, and saying what we claim. Program rules come from the WAC, HCA, DOH, DSHS, DCYF, Commerce,
paidleave.wa.gov and eCFR. The services database (3,746 sites, 79 resource types) comes from state and federal
lists (DOH WIC clinics, HRSA health centers, Head Start and ECEAP, DSHS offices, SAMHSA, NPPES and others) and from
organizations' own pages. We rejected WA 211 data (its terms forbid reuse), copied Google or Reddit reviews, private
child care businesses, and Unite Us data (used only to evaluate). Google ratings are fetched live for matched sites
and never affect ranking.

**Work completed.** Engine for 19 programs; needs-first intake (33 questions, about grade 3 reading level);
database of 3,746 sites; recommender; demo app from transcript to follow-up plan; 33 data rounds, the last ten a
row-by-row audit against each organization's own site (47 phone numbers fixed, 25 private addresses withheld,
43 rows removed, 1,047 rows linked to the organization's own page for that site).

**A second, smaller pipeline.** A teammate built a complementary prototype for King and Yakima counties: Claude
extracts eligibility rules and fit from the sources of 44 resources, each rule with a quoted passage, then ranks
eligible resources and explains why, using Google reviews as a fit signal. It explores letting the model extract
and rank where our main build uses hand-coded rules and code; details are in A9.

# 3. Evaluation and results

**Test design.** 26 synthetic clinic visits (AMB-01 to AMB-26) across Washington: 10 languages, ages 19 to 41,
rural and urban, and access limits such as no car, no phone, Deaf/ASL and unsheltered. For each case our tool gave a
top 3. Unite Us was searched by hand on Kaiser's public directory for each need the person asked for, scored two
ways: *as-is* (its first result) and *navigator-picked* (the best of its top 8). Each pick was scored 0 to 2 on need
match, eligibility, access, language and contact; **core fit** is the sum, out of 10.

**Results (26 cases, 78 slots per tool, version 7).**

| Metric | Ours | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|
| Core fit per slot (out of 10) | **8.22** | 6.40 | 6.87 |
| Needs the person asked for that the top 3 covers | **98%** | 52% | 83% |
| Picks the person very likely qualifies for | **61 of 78** | 27 of 78 | 43 of 67 |
| Picks the person clearly can't use | **1%** | 41% | 3% |
| Picks that directly match an asked need | 77% | 42% | **88%** |
| Case wins / ties / losses for ours | | 23 / 2 / 1 | 16 / 4 / 6 |

Unite Us ranks by distance, so 41% of its first results were things the person could not use (senior, veteran or
school-age programs). A navigator skimming its list cuts that to 3%, and still beats us on direct need match and
contact details, because most of our official datasets publish no hours. Across seven versions our core fit rose from
7.42 to 8.22 as the benchmark exposed bugs and gaps (A3).

**Supporting tests.** 306 synthetic edge-case profiles in all 39 counties pass all checks (12 known data gaps,
mostly staff languages no checked source lists). Three persona runs of 100 each showed that "eligible later" matters
as much as "now", that income lines are cliffs ($100 a month changed results for 9 of 90), and caught a wrong Basic
Food income line (130% instead of 200% of the poverty level). 47 synthetic transcripts with expected answers are
ready for intake testing (A4).

# 4. Limits and responsibility

**Failure case.** An early version 7 offered an online LGBTQIA+ parents' group as the emotional support pick in five
cases where nothing said the person was LGBTQIA+. We now offer identity-specific groups only when the person asks
for them. Separately, case AMB-06, a self-employed parent who had not opted in to paid leave, is the one asked need
we still cannot meet; the engine correctly says she does not qualify, but offers nothing in its place.

**Evaluation bias.** Claude ran the searches and scored both tools from a label-shuffled sheet; no human has
re-scored it yet. The same team wrote the cases and tuned the tool on them over seven versions, so they are not
held out, and two rubric items we left out of core fit reward our own design. Intake accuracy and cost per patient
have not been measured.

**Data and privacy.** Only 5% of sites (180 of 3,746) state a language of care, so language fit is weak for both tools. Tribal
programs appear only where the tribe's own public page lists them, quoting who they serve. Individual providers'
home addresses and named staff lines are excluded. No real person's data was used; real recordings would need
consent and HIPAA-compliant handling.

**Human oversight.** The navigator confirms every drafted answer before the engine runs. The engine is deterministic
and shows the rule and source behind each result, with *needs review* where rules are unclear (for example
immigrant eligibility after the 2025 federal law change, which we have not verified). Rules cite source ids, not
yet verbatim quoted passages.

# 5. Translation and next step

**Adopter (hypothesis).** A Washington community health center or First Steps maternity support provider, whose
navigators already screen pregnant patients, starting in one focus ZIP.

**Costs and constraints.** The engine and recommender are plain Python with no per-use model cost; the only model
call is the intake draft per visit (cost not yet measured). Constraints: keeping 3,746 sites current (we built
rebuild scripts and an audit process), recording consent and HIPAA, staff languages missing from public data, and
Unite Us's terms, which bar collecting its listings for further comparison without consent.

**Business model hypothesis.** Sold as a subscription to clinics and Apple Health managed care plans, which already
pay for care coordination. Two services the engine screens for are Apple Health benefits with verified billing
sources (First Steps maternity support and infant case management; non-emergency medical rides). Whether navigation
itself is reimbursable has not been checked.

**Next validation step.** A blinded human re-score of the 26-case benchmark, then a supervised pilot with navigators
at one clinic in a focus ZIP measuring intake accuracy on real visits (with consent), time per visit, and how many
referrals the person actually reaches at the 7-day follow-up.

\newpage

# Appendix

**A0. The 19 programs.** A *program* is a benefit with its own eligibility rules (the engine screens these). A *service* or *site* is a place that delivers help (the database's 3,746 rows, which are ranked, not screened).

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

**A1. Context figures.** From the team's competitor research (2026-12-04): about 50.6% of WIC-eligible pregnant
women in Washington get WIC; Medicaid pays for about 34.7% of Washington births; 82% of Washington pregnancy-related
deaths were judged preventable. Source pages are listed in the team's research notes (`docs/research.md`).

**A2. Navigator interviews.** 5 people already enrolled in benefits, in California, interviewed by the team. A small,
biased sample, treated as design hypotheses: ask about needs first, show the top 3 instead of ten programs, and turn
"eligible later" into dated follow-ups. Notes stay out of the repo because they contain names.

**A3. Benchmark history** (`evals/benchmark_unite_us/README.md`).

| Version | What changed | Core fit | Needs covered | Can't use |
|---|---|---|---|---|
| v1 | baseline | 7.42 | 65% | 5% |
| v2 | gap fill: energy aid, DSHS offices, paid leave and phone lines | 7.74 | 75% | 4% |
| v3 | rank uncovered needs first | 7.87 | 81% | 3% |
| v4 | direct help above hotlines; food banks outside Seattle | 8.13 | 86% | 3% |
| v5 | +303 sites (First Steps, home visiting, diaper banks) | 8.18 | 95% | 1% |
| v6 | domestic violence programs in all counties, rural clinics | 8.18 | 97% | 1% |
| v7 | service areas; identity groups only when asked | 8.22 | 98% | 1% |

Bugs the benchmark found and we fixed: Migrant Head Start offered to a family the rules screen out, dental clinics
counted as health coverage, addiction programs tagged as pregnancy support, a site placed 20 km from where it is.

**A4. Other evaluations.** Edge cases: `evals/site_recs/edge_cases/RESULTS.md` (306 of 306 pass, re-run
2026-12-06). Persona runs: `evals/persona_experiment/FINDINGS.md`. Transcript tests:
`evals/transcript_tests/README.md`. Scoring rubric: `RUBRIC.md` (seven dimensions, 0 to 2 each).

**A5. Data audit by source** (`data/services/AUDIT_SUMMARY.md`). Rows confirmed on the organization's own site:

| Source | Rows | Address confirmed | Contact confirmed |
|---|---|---|---|
| DSHS community services offices | 51 | 100% | 100% |
| HRSA health centers | 443 | 86% | 81% |
| First Steps maternity support | 131 | 92% | 89% |
| WIC clinics (non-tribal) | 180 | 66% | 73% |
| Head Start (non-tribal) | 251 | 42% | 83% |
| ECEAP preschool | 468 | 50% | 70% |
| Hand-added rows with quoted evidence | 1,221 | 84% | 72% |

"Not confirmed" means the organization's site does not list the site's address or phone (often no website); those
rows stay, and unknown facts stay blank rather than guessed.

**A6. Model and prompt.** Claude Opus 5.5 (`claude-opus-5-5`). The intake prompt is in `web/demo/extract.py`. There is
no ranking prompt: ranking is code in `data/services/recommend.py`.

**A7. Team.** Isaac led the work with Claude sessions (74 merged PRs). Meagan added Google place matching and live
ratings and hand-checked the matches; Venkat owned the web demo (lane C): he added key-question nudges and the visit summary (PR 43), then
reworked it as Easle (branch `web/openai-extraction`, not yet merged): the top 3 places drive the next steps,
follow-up plan and client message; follow-ups add the top 3 questions, an offer to call a place with the client and a
preview of agent-made calls; sources are shown in plain language ("Based on: HCA income standards, April 2026");
live Google reviews with a "Has reviews, fits priorities" filter; the data date and count in the header; and
pronoun-neutral wording. He also raised ambient listening as a data source in the team's discussion.

**A9. Teammate pipeline (King and Yakima counties).** As described in the team's draft: 44 resource records with
Claude-extracted rules, each quoting its source; five verdicts (eligible now, likely eligible, eligible later, needs
human review, not eligible); Claude ranks and explains; Google reviews through the Places API; 25 development
patients (355 patient-resource matches) plus held-out cases written by team members who had not seen the catalog.
Its failure case: a two-spirit patient was marked not eligible for the Ingersoll Gender Center. Its numbers are in
the teammate's files, not this repository, and are not repeated here.

**A8. Supporting material.** Repository `mantiswriter/eligibility-navigator` (docs hub: `docs/README.md`; full
summary: `docs/claude-work-summary.md`), results deck `docs/presentation/navigator_results_2026-12-05.pptx`, printable
intake form `summaries/intake-form/intake-form.pdf`.
