# Docs hub

Start with the overview, then pick what you need. Every page links to the files that hold the details, so a
teammate (or their Claude session) can go from a question to the evidence in two clicks.

| Page | What's in it |
|---|---|
| [overview.md](overview.md) | The problem, the users, what we built, the pitch in one paragraph, headline results |
| [architecture.md](architecture.md) | How intake, engine, services database, recommender and demo connect; file map |
| [data-sources.md](data-sources.md) | The data-check rule, sources used, sources rejected (211 and others), privacy rules |
| [results.md](results.md) | Benchmark vs Unite Us (v1 to v7), persona runs, edge cases, caveats |
| [research.md](research.md) | User interviews, competitor landscape, why Unite Us was the benchmark |
| [status.md](status.md) | Open PRs, work in progress, open team decisions, known gaps, next steps |
| [glossary.md](glossary.md) | Program names, statuses and acronyms |
| [claude-work-summary.md](claude-work-summary.md) | What Claude built over the 3 days, how it was tested, the data audit, and what's still open (2026-12-06) |
| [working-with-claude.md](working-with-claude.md) | How teammates should run their own Claude sessions on this repo, with example prompts |
| [intake-fields.md](intake-fields.md) | Shared contract: the intake fields (survey v3) |
| [api.md](api.md) | Shared contract: `POST /eligibility` (stub; not built yet) |
| [presentation/](presentation/) | The results deck (`navigator_results_2026-12-05.pptx`) |

Also at the repo root: [`CLAUDE.md`](../CLAUDE.md) (rules and a "where to look" table) and
[`DECISIONS.md`](../DECISIONS.md) (decision log).

Repeatable workflows are Claude skills in [`.claude/skills/`](../.claude/skills/):

| Skill | Use it to |
|---|---|
| `data-check` | Check any source (dataset, web page, PDF, program document) before it goes into the repo |
| `add-service-resource` | Add an organization or a whole source to the services database |
| `rebuild-services-db` | Rebuild `data/services/out/` and check the build report |
| `run-evals` | Run tests, the 306 edge-case profiles and the persona runs |
| `rescore-unite-us-benchmark` | Re-run our top 3 on the 26 benchmark cases and score a new version (v8, ...) |
| `add-program` | Add or change a program rule in the engine, with its cited source |
| `run-demo` | Start the demo app, saved or live extraction |

Numbers in these docs are as of **2026-12-06, main after PR 84** (3,746 services, 19 programs, 306 edge cases;
benchmark v7 from 2026-12-05). When they change, update `results.md` and `status.md` in the same PR.
