# CLAUDE.md

Instructions for every teammate's Claude session in this repo. Read this before doing anything.

## Start here (for a fresh Claude session)

This is a 3-day women's health hackathon project: a **Washington State perinatal benefits and services navigator**
for clinicians and social workers. It screens a pregnant or postpartum person for 19 programs with a deterministic
rules engine, then recommends the top 3 nearby places to go, each backed by a cited public source.

1. Read [`docs/README.md`](docs/README.md): the hub. It links every summary below.
2. To answer a question, use the **"where to look"** table below, then open the file it names. Quote numbers from
   the files, not from memory: results changed many times (v1 to v7) during the hackathon.
3. To do repeatable work (add a resource, rebuild the database, run evals, re-score the benchmark, run the demo),
   use the skills in [`.claude/skills/`](.claude/skills/). Each `SKILL.md` is a step-by-step recipe.
4. Before you change anything, check [`docs/status.md`](docs/status.md) for open PRs and work in progress on other
   branches, so you don't collide with them.

### What is built vs. planned

The lane folders `extraction/`, `engine/`, `api/` hold only READMEs. The working code lives here:

| Piece | Where it actually is |
|---|---|
| Rules engine (19 programs, deterministic) | `evals/persona_experiment/v3/engine_v3.py` (prototype; the Lane B engine will replace it) |
| Intake survey (needs-first, v3) | `evals/persona_experiment/v3/survey_v3.json` → `SURVEY_V3.md`; contract in `docs/intake-fields.md` |
| Services database (3,746 WA sites, 39 counties, after the rounds 24 to 33 audit) | `data/services/` (`build.py`, `sources/`, `curated/`, `manual/`, `out/`) |
| Top-3 site recommender | `data/services/recommend.py` |
| Demo web app (transcript → form → eligibility → top 3 → follow-up) | `web/demo/` (`python3 web/demo/server.py`) |
| Benchmark vs Unite Us (26 synthetic visits) | `evals/benchmark_unite_us/` |
| Persona experiments (runs 1–3) and edge cases | `evals/persona_experiment/`, `evals/site_recs/edge_cases/` |

Everything is stdlib Python 3.8+. No install is needed except for live Claude extraction in the demo.

### Where to look

| Question | Read |
|---|---|
| What is this, who is it for, what's the pitch? | `docs/overview.md` |
| How do the pieces fit together? | `docs/architecture.md` |
| Which programs, which rules, which sources? | `evals/persona_experiment/v3/engine_v3.py` (`PROGRAMS`, each rule's source id), `v2/SOURCES_RUN2.md`, `v3/SOURCES_RUN3.md` |
| Which data sources did we use or reject, and why? | `docs/data-sources.md`, then `data/services/SOURCES.md` (generated, complete) |
| Why no 211 data? | `docs/data-sources.md` § 211 |
| Benchmark numbers and their history | `docs/results.md`, then `evals/benchmark_unite_us/README.md` |
| What did the persona runs show? | `evals/persona_experiment/FINDINGS.md` |
| What did user interviews teach us? | `docs/research.md` |
| Why was X decided? | `DECISIONS.md` |
| What's unfinished or waiting on the team? | `docs/status.md` |
| What does a term mean (FPL, MSS, NEMT, doubled-up, likely fit...)? | `docs/glossary.md` |
| How does a record look / what does a field mean? | `data/services/README.md` § Record schema, `data/services/lib/schema.py` |
| How does ranking work? | `evals/site_recs/README.md`, docstring of `data/services/recommend.py` |

## Goal

Build an eligibility navigator for pregnancy and postnatal programs. Program documents become structured eligibility rules, each linked to verified source text. A care navigator enters circumstances and sees programs the client qualifies for now, later, and what info is missing. Decisions are made by a **deterministic rules engine**; no LLM is called at decision time.

## Lanes (folder ownership)

- **A: Extraction** owns `/extraction`: ingest and chunk docs with anchors, LLM extraction to JSON matching `schema/rule.schema.json`, verify every `source_quote` appears verbatim in the source.
- **B: Engine + API** owns `/engine` and `/api`: deterministic evaluation of rules against intake; `POST /eligibility` per `docs/api.md`.
- **C: Web** owns `/web`: intake form, now/later/missing-info results, click-to-source view, rule review UI.
- **D: Data + evals** owns `/data` and `/evals`: source documents, reviewed rules, test personas and expected outcomes.

Shared contracts: `/schema`, `/docs`, `DECISIONS.md`, this file, and `.claude/skills/`.

## Rules

1. **Stay in your lane.** Don't edit another lane's folder without asking its owner first. If you need something from another lane, open an issue or ask in chat.
2. **Shared contracts change by PR only**, and the PR must say who it affects. Log the decision in `DECISIONS.md`.
3. **Pull `main` before every session**: `git checkout main && git pull`.
4. **Branch + small PRs.** Branch name: `<lane>/<short-task>` (e.g. `engine/income-rules`). Keep PRs small and merge often. Never push directly to `main`.
5. **No LLM at decision time.** The engine must be deterministic and explainable.
6. **Every rule cites its source.** `source_quote` must be an exact substring of the document at `source_doc` / `page`.
7. **No real personal data.** Use synthetic personas only. Synthetic person ids start with `SYN`. Never commit a real transcript, referral, interview note or participant name.
8. **Data-check every source before it goes in** (project rule): it must be **official** (the publisher itself, not a re-list), **current**, **publicly usable under its terms**, and **say what we claim**. Commit only what passes, and list it with its check (`data/services/SOURCES.md` is generated from each module's `SOURCE` dict). Record failures too, with the reason. See `.claude/skills/data-check/`.
9. **Never guess a fact about a service.** Unknown stays blank, and blank never excludes a site or lowers its score. Identity fit (LGBTQ+ affirming, culturally specific, faith-based) only from the organization's own words.
10. Keep it simple: this is a 3-day hackathon. Prefer working end-to-end over polished.

## Hard "no" list (already decided; don't re-argue without the team)

- **No WA 211 data**, not even through a browser: wa211.org/policies forbids scraping, reuse and redistribution. The DOH resource search (pprs/ccwa) is licensed from 211, so it is out too. Linking people to wa211.org is fine.
- **Emerald City Resource Guide**: discovery only (King County 2-1-1 helped build it). Add an org only from its own site.
- **No copied reviews** from Google, Yelp or Reddit. Store search links only (`review_links`).
- **Tribal programs only from the tribe's own public page** (data sovereignty; team decision 2026-12-06, replacing
  link-level only). Add one as a row only when the tribe's own page lists it, quote who it serves (members only or
  open to all), and add nothing beyond that page. State, federal or third-party lists of tribal programs are
  discovery only. Tribal and migrant/seasonal Head Start are still never recommended (we don't screen those statuses).
- **No individual people as service rows**: NPPES individual providers (NPI-1, often home addresses) are excluded
  by default, and contact names, personal phones and emails are dropped. Organizations registered under a
  person's own name (about 6 NPI-2 rows, e.g. a solo midwife's LLC) are an **open team decision** (`docs/status.md`).
- **Unite Us data is for evaluation only.** Nothing from it goes into `data/` or the recommender.
- **No private child care centers or preschools as rows** (Isaac, 2026-12-05; e.g. Goddard School). Child care rows
  are only free or public programs: Head Start, Early Head Start, ECEAP, subsidy help (Working Connections) and
  referral lines (Child Care Aware). The tags `child_care_center` and `infant_care` are retired and fail validation.

## Conventions

- Rule JSON validates against `schema/rule.schema.json`.
- Money in whole US dollars per month unless the field says otherwise; dates in ISO 8601.
- Put a short README in your lane folder saying how to run it.
- Plain language in user-facing text (the survey reads at about grade 3).
- Tests: `python3 -m unittest discover -s data/services/tests`, `python3 -m unittest discover web/demo/tests`,
  `python3 evals/site_recs/edge_cases/run.py` (exits 1 on a failed check). Run them before every PR that touches
  `data/services/` or the engine.
