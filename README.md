# Eligibility Navigator

A 3-day women's health hackathon project. We turn pregnancy and postnatal program documents (Medicaid, WIC, SNAP, home visiting, paid family leave) into structured eligibility rules. Each rule links back to the source text it came from. A care navigator enters a client's circumstances and sees which programs she qualifies for **now**, which she may qualify for **later**, and what **missing info** would settle the rest.

## Start here

New to the repo (or a fresh Claude session)? Read [`CLAUDE.md`](CLAUDE.md), then the docs hub
[`docs/README.md`](docs/README.md): overview, architecture, data sources, results, status and open questions,
glossary. Repeatable workflows are Claude skills in [`.claude/skills/`](.claude/skills/). What actually runs today:

```bash
python3 web/demo/server.py                       # demo at http://localhost:8765
python3 -m unittest discover -s data/services/tests
python3 evals/site_recs/edge_cases/run.py        # 100 synthetic edge-case profiles
```

## Architecture

```
program docs ─► ingest + chunk (with anchors) ─► LLM extraction to strict JSON rules
            ─► verify source quotes ─► human review UI ─► rules store
intake form ─► deterministic rules engine (no LLM at decision time) ─► now / later / missing-info
            ─► click any result to see the source text
```

## Lanes (who owns what)

| Lane | Folder(s) | Owner |
|------|-----------|-------|
| A: Extraction | `/extraction` | _TBD_ |
| B: Engine + API | `/engine`, `/api` | _TBD_ |
| C: Front end | `/web` | _TBD_ |
| D: Data + evals | `/data`, `/evals` | _TBD_ |

Shared contracts live in `/schema` and `/docs`. Change them only with a PR the whole team sees.

## Key files

- [`CLAUDE.md`](CLAUDE.md): working rules for everyone and their Claude sessions
- [`schema/rule.schema.json`](schema/rule.schema.json): the eligibility rule format
- [`docs/api.md`](docs/api.md): the `POST /eligibility` contract
- [`docs/intake-fields.md`](docs/intake-fields.md): what the intake form collects
- [`DECISIONS.md`](DECISIONS.md): decisions we've made and why

## Getting started

```bash
git clone https://github.com/mantiswriter/eligibility-navigator.git
cd eligibility-navigator
git checkout -b <lane>/<short-task>
```
