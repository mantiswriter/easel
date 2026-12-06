# Washington Perinatal Benefits Navigator

A 3-day women's health hackathon project (December 4 to 6, 2026). It helps **care navigators** (clinicians, social
workers, community health workers) working with a pregnant or postpartum person in Washington State answer two
questions: *what can this person get, now and later?* and *where should they go first?*

1. A clinic visit is recorded. Claude drafts the intake form from the transcript, quoting the exact words behind
   every answer (a quote that is not an exact substring of the transcript is thrown away).
2. The navigator confirms or fixes each answer.
3. A **deterministic rules engine** (plain Python, no AI) screens the person for **19 WA programs** (Apple Health,
   WIC, Basic Food, Paid Leave, First Steps, Early Head Start and more) and says *eligible now*, *eligible later
   (from a date)*, *likely fit*, *missing info*, *needs review* or *not eligible*, with the rule and the official
   source behind each answer.
4. A deterministic recommender picks the **top 3 nearby places** to go, from a checked database of **3,746 WA
   services in all 39 counties**.
5. The tool writes a dated **follow-up plan** for the navigator (ask the missing questions, file the paid leave
   claim 30 days before the due date, add the baby to Apple Health, a 7-day "did they reach it?" call).

**Every person in this repo is synthetic** (ids start with `SYN`, `AMB-`, `EDGE-`, `DEMO-` or `NEW-`). No real
patient, transcript or interview note is stored here.

## For judges: where to look

| You want | Open |
|---|---|
| The submission write-up | [`docs/submission/writeup.pdf`](docs/submission/writeup.pdf) (source: `writeup.md` beside it) |
| The pitch, users and what we built, in one page | [`docs/overview.md`](docs/overview.md) |
| Results and their caveats | [`docs/results.md`](docs/results.md) |
| The demo, step by step with screenshots | [`web/demo/README.md`](web/demo/README.md), [`web/demo/screenshots/`](web/demo/screenshots/) |
| How the pieces fit together | [`docs/architecture.md`](docs/architecture.md) |
| Where every data source came from, and what we refused | [`docs/data-sources.md`](docs/data-sources.md), [`data/services/SOURCES.md`](data/services/SOURCES.md) |
| The row-by-row data audit | [`data/services/AUDIT_SUMMARY.md`](data/services/AUDIT_SUMMARY.md) |
| Why each decision was made | [`DECISIONS.md`](DECISIONS.md) |
| What's unfinished | [`docs/status.md`](docs/status.md) |
| How the team worked with Claude | [`docs/claude-work-summary.md`](docs/claude-work-summary.md), [`docs/working-with-claude.md`](docs/working-with-claude.md) |
| Terms (FPL, MSS, NEMT, likely fit...) | [`docs/glossary.md`](docs/glossary.md) |

## Run it (2 minutes)

Everything is standard-library Python 3.8 or newer. Nothing to install.

```bash
git clone https://github.com/mantiswriter/eligibility-navigator.git
cd eligibility-navigator
python3 web/demo/server.py          # then open http://localhost:8765 and pick DEMO-01
```

The demo runs offline on saved extractions of the bundled synthetic visits. Live extraction from a pasted
transcript needs `pip install anthropic` and an Anthropic API key (see [`web/demo/README.md`](web/demo/README.md)).

Tests and evaluations (all pass on `main` as of 2026-12-06):

```bash
python3 -m unittest discover -s data/services/tests       # services database and recommender (90 tests)
python3 -m unittest discover web/demo/tests               # demo, end to end on every sample (23 tests)
python3 evals/site_recs/edge_cases/run.py                 # 306 synthetic edge-case profiles, all 39 counties
python3 -m unittest discover -s evals/transcript_tests/tests
python3 -m unittest discover -s data/services/places/tests
python3 -m unittest discover -s data/services/ratings/tests
```

## Headline results

On 26 synthetic clinic visits, our top 3 against **Unite Us** (the directory behind Kaiser Permanente's public
resource hub), benchmark version 7:

| | Ours | Unite Us, first result | Unite Us, navigator-picked |
|---|---|---|---|
| Core fit per pick (out of 10) | **8.22** | 6.40 | 6.87 |
| Needs the person asked for that the top 3 covers | **98%** | 52% | 83% |
| Picks the person clearly can't use | **1%** | 41% | 3% |
| Picks that directly match an asked need | 77% | 42% | **88%** |

**Caveats, every time these are quoted:** Claude ran the searches and scored both tools from a label-shuffled
sheet; a human blind re-score is still pending. The team wrote the cases and tuned the tool on them. Version 7 was
scored on 2026-12-05, before the data audit (rounds 24 to 33) that brought the database to 3,746 checked rows; it
has not been re-scored since. Details: [`docs/results.md`](docs/results.md) and
[`evals/benchmark_unite_us/README.md`](evals/benchmark_unite_us/README.md).

Also: 306 of 306 edge-case profiles pass ([`RESULTS.md`](evals/site_recs/edge_cases/RESULTS.md)), three persona
runs of 100 ([`FINDINGS.md`](evals/persona_experiment/FINDINGS.md)), and 47 transcript extraction tests with
expected answers ([`evals/transcript_tests/`](evals/transcript_tests/)).

## Where the code is

The day-1 plan split the work into four lanes (A extraction, B engine and API, C web, D data and evals). Lane D's
prototype became the working end-to-end system, so the working code lives in `data/`, `evals/` and `web/demo/`.
The `extraction/`, `engine/` and `api/` folders hold only a README describing the planned version.

| Piece | Where |
|---|---|
| Rules engine (19 programs, deterministic, each rule cites a source id) | [`evals/persona_experiment/v3/engine_v3.py`](evals/persona_experiment/v3/engine_v3.py) |
| Intake survey (needs-first, about grade 3 reading level) | [`survey_v3.json`](evals/persona_experiment/v3/survey_v3.json), readable as [`SURVEY_V3.md`](evals/persona_experiment/v3/SURVEY_V3.md); printable [`intake-form.pdf`](summaries/intake-form/intake-form.pdf) |
| Program rule sources (WAC, HCA, DOH, DSHS, DCYF, eCFR...) | [`data/SOURCES.md`](data/SOURCES.md), [`data/VERIFICATION.md`](data/VERIFICATION.md), [`SOURCES_RUN3.md`](evals/persona_experiment/v3/SOURCES_RUN3.md) |
| Services database (3,746 sites, 79 resource types, rebuildable) | [`data/services/`](data/services/README.md): `build.py`, `sources/`, `curated/`, `manual/`, built output in `out/` |
| Top-3 recommender | [`data/services/recommend.py`](data/services/recommend.py) |
| Demo app (transcript → intake → eligibility → top 3 → follow-up) | [`web/demo/`](web/demo/README.md) |
| Benchmark against Unite Us | [`evals/benchmark_unite_us/`](evals/benchmark_unite_us/README.md) |
| Edge cases, persona runs, transcript tests | [`evals/`](evals/README.md) |
| Plain-language summaries and figures | [`summaries/`](summaries/README.md) |
| Repeatable workflows (add a resource, rebuild, run evals, re-score) | [`.claude/skills/`](.claude/skills/) |

## Rules we held to

- **No AI at decision time.** Claude only drafts the intake; a person confirms it; eligibility and ranking are code.
- **Every data source is checked before it goes in:** official (from the publisher), current, publicly usable under
  its terms, and saying what we claim. Rejected sources are listed with the reason. We use no WA 211 data (its terms
  forbid reuse), no copied reviews, and Unite Us only for evaluation.
- **Never guess a fact about a service.** Unknown stays blank, and blank never lowers a site's rank.
- **Tribal programs only from the tribe's own public page.** No individual people as service rows.

The full working rules for the team and their Claude sessions are in [`CLAUDE.md`](CLAUDE.md).

## Team

Isaac led the build with Claude sessions. Meagan added Google place matching and live ratings and hand-checked the
matches. Venkat owned the web demo: key-question nudges and the visit summary, then the Easel rework on branch
`web/openai-extraction` (not merged yet). Contributions are credited in the submission write-up.
