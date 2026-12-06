# Easel: Washington perinatal benefits and services navigator

Built in 3 days for the Women's Health Research Acceleration Challenge (December 4–6, 2026).

> **📄 Read the submission write-up: [Easel_Brown_Team1.pdf](docs/submission/Easel_Brown_Team1.pdf)** (problem, approach, evaluation, limits and next step; 5 pages)
>
> **🎞️ See the pitch deck: [Easel_pitch_2026-12-06.pptx](docs/presentation/Easel_pitch_2026-12-06.pptx)** (5 slides, 3-minute pitch with demo recordings; 16 MB, use Download on GitHub)

**For** clinicians and social workers (care navigators) working with a pregnant or postpartum client in Washington
State. **The bottleneck:** a client may qualify for a dozen programs (Apple Health, WIC, Basic Food, paid leave,
home visiting, child care subsidy, housing help), each with its own rules, and resource directories list places
near you without saying whether **this person** qualifies or which place fits what they asked for.

**Easel** turns a visit transcript into a checked intake, an eligibility screen for 19 WA programs, the top 3
nearby places for the needs the client asked for, and a dated follow-up plan.

- **Live demo:** https://easel-wa.vercel.app (login in [`web/demo/README.md`](web/demo/README.md)). Its code is in `web/demo/`.
- All data in this repo is **synthetic**. Never paste a real visit into the demo.

## How it works

```
visit transcript ─► model drafts the intake, every answer quoted word for word from the transcript
                 ─► navigator confirms or edits (estimated or sensitive answers must be ticked)
                 ─► deterministic rules engine: 19 programs → eligible now / later / missing info / not eligible,
                    each with rule ids and the official source it cites (no AI decides eligibility)
                 ─► recommender: top 3 nearby places for the client's needs, in their order of priority
                 ─► follow-up plan: dated navigator tasks and a plain-text message for the client
```

**Where AI is used:** only the intake draft. The model (Claude `claude-opus-5-5` or OpenAI `gpt-6.2-sol`; the live
demo uses OpenAI) reads the transcript and returns each answer with its exact quote; a quote that isn't a word-for-word
substring of the transcript is dropped and the field flagged. Eligibility, ranking and the follow-up plan are plain
Python with no model call. The team built it with Claude Code; working rules are in [`CLAUDE.md`](CLAUDE.md) and repeatable workflows in [`.claude/skills/`](.claude/skills/).

## Run it

Stdlib Python 3.8+, no install.

```bash
python3 web/demo/server.py                            # demo at http://localhost:8765
python3 -m unittest discover web/demo/tests           # demo tests
python3 -m unittest discover -s data/services/tests   # services database tests
python3 evals/site_recs/edge_cases/run.py             # 306 synthetic edge-case profiles, all 39 counties
```

Without an API key the demo runs on its saved sample extractions. For live extraction set `OPENAI_API_KEY` or
`ANTHROPIC_API_KEY`. More (Codespaces, hosting): [`web/demo/README.md`](web/demo/README.md).

## Example input and output

**Input** (`web/demo/samples/DEMO-01.json`, synthetic): a prenatal visit in Tacoma (ZIP 98405) with a Spanish
interpreter. The client is 24 weeks pregnant, uninsured, lives with a partner and a 3-year-old, household income
about $4,000 a month, and asks for help with health coverage, food, child care and time off work.

**Output:**
- **Programs:** 7 eligible now (Apple Health pregnancy, Apple Health for Kids, WIC, Perinatal Support Washington,
  WA Diaper Program, Working Connections Child Care, county housing coordinated entry), 3 later, 3 missing info,
  6 not eligible. Each with the reason, e.g. "Income $4000 <= $5913 for 4 (unborn counted). Immigration status not
  required.", and the rule's official source.
- **Top 3 places:** Child Care Aware of Washington Family Center (child care), Sea Mar CHC Tacoma S. Cushman Ave.
  (health coverage), Sea Mar CHC Tacoma (food).
- **Follow-up:** "Call client: did they reach Child Care Aware…?" on 2026-12-12, and one question still to ask
  (immigration status, which decides Basic Food and TANF).

## Evaluation

All cases are synthetic. Details and caveats: [`docs/results.md`](docs/results.md).

| Test | Cases | Baseline | Result |
|---|---|---|---|
| Benchmark vs Unite Us (Kaiser's public directory), v7 | 26 visits, written by the team | Unite Us first result; a navigator picking from its top 8 | Core fit 8.22 /10 vs 6.40 as-is and 6.87 navigator-picked; asked needs covered 98% vs 52% / 83%. Unite Us wins on direct need match (88% vs 77%). |
| Top 3 fits the client's priorities (DeepEval G-Eval, judge `gpt-5.4`, pass ≥ 0.6) | 25 (`web/demo/evals/cases/`) | Kaiser's directory searched by hand for the right needs | Easel mean 0.40, 5/25 pass; Kaiser 0.21, 1/25 |
| Same, **held out** | 25 (`web/demo/evals/heldout/`) | Kaiser not run yet on this set | Easel mean 0.31, 4/25 pass. Intake matched the answer sheet in 23/25. |

**Read these with care:** the first two sets were also used to improve Easel (each version re-scored the same
cases), so they are not held out. The held-out set was written blind to Easel's code and data, sealed with sha256
hashes before any run (`heldout/SEALS.txt`), and never tuned on. Easel scores lower there (0.31 vs 0.40), which is
the honest number: many held-out needs (eviction legal help, dental care, debt, grief support) are outside what a
perinatal services database covers well. One rater (a model) judged both tools; a blind
human re-score is pending.

### A failure case

- **Input:** `SYN-EASEL-15`, Olympia. The client is 5 months pregnant, discloses intimate partner violence, and
  needs safety, a confidential place to stay with a 4-year-old, and help getting a protection order.
- **Output:** a utility voucher (counted as "housing"), an eviction defense line, and a prevention education
  program. Judge score 0.10.
- **Why:** the recommender's "housing" need covers rent and utility help as well as shelter, so a utility voucher
  "covered" housing, and domestic violence shelters weren't ranked first for the safety need.
- **How a user would notice:** the navigator sees the three places and the need each one covers before anything
  is sent, and the "needs not covered" list. The fix is a separate DV-shelter need, not done yet.

## Where to look

| You want | Open |
|---|---|
| The submitted write-up | [`docs/submission/Easel_Brown_Team1.pdf`](docs/submission/Easel_Brown_Team1.pdf) |
| The pitch deck | [`docs/presentation/Easel_pitch_2026-12-06.pptx`](docs/presentation/Easel_pitch_2026-12-06.pptx) |
| The pitch, users and what we built | [`docs/overview.md`](docs/overview.md) |
| Results and their caveats | [`docs/results.md`](docs/results.md) |
| Where every data source came from, and what we refused | [`docs/data-sources.md`](docs/data-sources.md), [`data/services/SOURCES.md`](data/services/SOURCES.md) |
| The row-by-row data audit | [`data/services/AUDIT_SUMMARY.md`](data/services/AUDIT_SUMMARY.md) |
| Why each decision was made | [`DECISIONS.md`](DECISIONS.md) |
| What's unfinished | [`docs/status.md`](docs/status.md) |

## Repo map

| Piece | Where it is |
|---|---|
| Demo web app (transcript → intake → eligibility → top 3 → follow-up) | `web/demo/` |
| Rules engine, 19 programs | `evals/persona_experiment/v3/engine_v3.py` |
| Intake survey (v3) | `evals/persona_experiment/v3/survey_v3.json`, contract in `docs/intake-fields.md` |
| WA services database (3,746 sites, 79 resource types, all 39 counties; no 211 data) | `data/services/` |
| Top 3 recommender | `data/services/recommend.py` |
| Evals: Unite Us benchmark, persona runs, edge cases | `evals/` |
| Demo evals: 25 cases, 25 held-out cases, DeepEval runner | `web/demo/evals/` |
| Docs hub: overview, architecture, data sources, results, status | `docs/README.md` |
| Decisions and why | `DECISIONS.md` |

`extraction/`, `engine/` and `api/` hold only READMEs: the planned production pieces. The working code is in the
places above.

## Contributing

Read [`CLAUDE.md`](CLAUDE.md) first (lanes, data rules, the hard "no" list). Branch as `<lane>/<short-task>`, keep
PRs small, never push to `main`.
