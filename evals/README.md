# Evals (Lane D)

Test personas with expected now/later/missing-info outcomes.

- [`transcript_tests/`](transcript_tests/): 42 synthetic appointment transcripts with the intake answers Claude should extract, a paste-in prompt, and an offline scoring page (`compare.html`) for testing extraction on any computer.
- [`persona_experiment/`](persona_experiment/): synthetic persona experiments. Run 1 covers 5 programs. Run 2 (`v2/`) covers 14 government and nonprofit programs with intake v2. Run 3 (`v3/`) covers 18 programs with a needs-first survey ([SURVEY_V3.md](persona_experiment/v3/SURVEY_V3.md)), top 3 next steps and a follow-up schedule. Findings are in [FINDINGS.md](persona_experiment/FINDINGS.md).
