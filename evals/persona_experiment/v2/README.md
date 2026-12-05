# Run 2 (Lane D experiment)

**Synthetic personas only.** Run 2 evaluates 14 Washington programs, government and nonprofit, with intake v2 and workflow helpers. Findings are at the top of [`../FINDINGS.md`](../FINDINGS.md). Sources are in [`SOURCES_RUN2.md`](SOURCES_RUN2.md).

```bash
python3 evals/persona_experiment/v2/generate_personas_v2.py   # -> evals/personas/synthetic_wa_personas_run2_100.csv
python3 evals/persona_experiment/v2/run_v2.py                 # -> v2/results/
```

| File | What |
|---|---|
| `engine_v2.py` | Prototype evaluator for 14 programs with statuses `eligible_now`, `eligible_later`, `likely_fit`, `needs_review`, `missing_info` and `not_eligible`. Also contains `action_plan()`, `plan_questions()` (skip logic) and borderline flags. **It is not the Lane B engine.** |
| `results/synthetic_wa_personas_run2_100_with_eligibility.csv` | One row per persona: inputs; status, start, missing fields, sources and note per program; questions asked; and the action plan. |
| `results/run2_results_long.csv` | One row per persona × program, with source URLs. |
| `results/stats_run2.json` | Aggregates quoted in FINDINGS. |

Each program defines its household size from adults, children's ages and expected babies. The engine treats "not sure" answers as missing. Questions are ordered by how much they drive results, and immigration status comes last and is optional.
