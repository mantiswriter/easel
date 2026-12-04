# Run 3: needs-first survey, follow-ups, 18 programs

Prototype only (Lane D evals). Not the Lane B engine. Stdlib Python, deterministic, no LLM.

```
python3 evals/persona_experiment/v3/generate_personas_v3.py   # -> evals/personas/synthetic_wa_personas_run3_100.csv (seed 20261206)
python3 evals/persona_experiment/v3/run_v3.py                 # -> v3/results/
python3 evals/persona_experiment/v3/render_survey.py          # -> v3/SURVEY_V3.md (reading level check)
```

- `survey_v3.json`: the survey spec (plain text, answers incl. "Prefer not to answer", why we ask, skip rule, wording source). `SURVEY_V3.md` is generated from it.
- `engine_v3.py`: 18 programs (run 2's 14 plus child care, Apple Health rides, housing coordinated entry, CYSHCN), doubled-up housing, `declined` status, needs-ranked top 3 next steps, dated follow-up schedule, client text with official links.
- `run_v3.py`: runs all personas, writes `results/run3_results_long.csv`, `results/synthetic_wa_personas_run3_100_with_eligibility.csv` and `results/stats_run3.json`, and checks that needs and preferences never change a status.
- `SOURCES_RUN3.md`: every new source and survey wording source with its check result.

Findings: see `../FINDINGS.md` (run 3 section at the top). All personas are synthetic.
