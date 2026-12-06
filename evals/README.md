# Evals (Lane D)

Every person here is synthetic.

- [`benchmark_unite_us/`](benchmark_unite_us/README.md): our top 3 against Unite Us on 26 synthetic clinic visits, versions v1 to v7.
- [`site_recs/`](site_recs/README.md): top 3 places for the run 3 personas, and [`edge_cases/`](site_recs/edge_cases/README.md): 306 profiles in all 39 counties with pass/fail checks (`python3 evals/site_recs/edge_cases/run.py`).
- [`personas/`](personas/README.md): the persona inputs for runs 1 to 3.
- [`transcript_tests/`](transcript_tests/): 47 synthetic appointment transcripts with the intake answers Claude should extract, a paste-in prompt, and an offline scoring page (`compare.html`) for testing extraction on any computer.
- [`persona_experiment/`](persona_experiment/): synthetic persona experiments. Run 1 covers 5 programs. Run 2 (`v2/`) covers 14 government and nonprofit programs with intake v2. Run 3 (`v3/`) covered 18 programs (the engine now screens 19) with a needs-first survey ([SURVEY_V3.md](persona_experiment/v3/SURVEY_V3.md)), top 3 next steps and a follow-up schedule. Findings are in [FINDINGS.md](persona_experiment/FINDINGS.md).
