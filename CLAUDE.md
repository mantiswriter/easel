# CLAUDE.md

Instructions for every teammate's Claude session in this repo. Read this before doing anything.

## Goal

Build an eligibility navigator for pregnancy and postnatal programs. Program documents become structured eligibility rules, each linked to verified source text. A care navigator enters circumstances and sees programs the client qualifies for now, later, and what info is missing. Decisions are made by a **deterministic rules engine**; no LLM is called at decision time.

## Lanes (folder ownership)

- **A: Extraction** owns `/extraction`: ingest and chunk docs with anchors, LLM extraction to JSON matching `schema/rule.schema.json`, verify every `source_quote` appears verbatim in the source.
- **B: Engine + API** owns `/engine` and `/api`: deterministic evaluation of rules against intake; `POST /eligibility` per `docs/api.md`.
- **C: Web** owns `/web`: intake form, now/later/missing-info results, click-to-source view, rule review UI.
- **D: Data + evals** owns `/data` and `/evals`: source documents, reviewed rules, test personas and expected outcomes.

Shared contracts: `/schema`, `/docs`, `DECISIONS.md`, this file.

## Rules

1. **Stay in your lane.** Don't edit another lane's folder without asking its owner first. If you need something from another lane, open an issue or ask in chat.
2. **Shared contracts change by PR only**, and the PR must say who it affects. Log the decision in `DECISIONS.md`.
3. **Pull `main` before every session**: `git checkout main && git pull`.
4. **Branch + small PRs.** Branch name: `<lane>/<short-task>` (e.g. `engine/income-rules`). Keep PRs small and merge often. Never push directly to `main`.
5. **No LLM at decision time.** The engine must be deterministic and explainable.
6. **Every rule cites its source.** `source_quote` must be an exact substring of the document at `source_doc` / `page`.
7. **No real personal data.** Use synthetic personas only.
8. Keep it simple: this is a 3-day hackathon. Prefer working end-to-end over polished.

## Conventions

- Rule JSON validates against `schema/rule.schema.json`.
- Money in whole US dollars per month unless the field says otherwise; dates in ISO 8601.
- Put a short README in your lane folder saying how to run it.
