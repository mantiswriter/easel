---
name: run-evals
description: Run the project's tests and evaluations (unit tests, 306 edge-case profiles, run 3 persona experiment, site recommendations) and report what changed. Use before a PR touching data/services, the engine or the demo, or when asked how the tool performs.
---

# Run the evals

All stdlib Python, deterministic and seeded. Synthetic data only.

## Fast checks (run before every relevant PR)
```bash
python3 -m unittest discover -s data/services/tests     # 90 tests after PR 84
python3 -m unittest discover web/demo/tests             # 4 tests; all 27 demo samples end to end
python3 evals/site_recs/edge_cases/run.py               # 306 profiles; exits 1 on any failed check
```
Edge cases after PR 84: 306 pass, 0 fail, 12 known gaps (mostly language), 17 warnings. It rewrites `intake.csv`, `recs.json`,
`RESULTS.md`; commit those if they changed. Checks live in `personas_src.py` (`expect`, `known_gap`).

## Persona experiment, run 3 (engine changes)
```bash
python3 evals/persona_experiment/v3/run_v3.py           # -> v3/results/, prints stats; checks needs never change a status
python3 evals/persona_experiment/v3/render_survey.py    # if survey_v3.json changed (reading level)
```
FINDINGS.md quotes a results hash (`bcd55002d68cf4fa`); if it changes, say what changed and update the numbers you
quote. Don't regenerate personas (`generate_personas_v3.py`, seed 20261206) unless asked: it changes every number.
Runs 1 and 2 are frozen history; re-run them only to reproduce (`evals/persona_experiment/README.md`, `v2/README.md`).

## Site recommendations for the 100 run 3 personas
```bash
python3 data/services/recommend.py \
  --personas evals/persona_experiment/v3/results/synthetic_wa_personas_run3_100_with_eligibility.csv \
  --out-dir evals/site_recs
```
Report: personas with 3 sites, asked needs met directly / at all, exclusions, gaps by need
(see `evals/site_recs/README.md` for the last numbers).

## Report
Give pass/fail counts, what moved vs. the last committed results (`git diff --stat`), and any new failure with the
profile id and the pick that caused it. Re-run only what failed while fixing.
