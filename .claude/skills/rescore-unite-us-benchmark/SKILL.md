---
name: rescore-unite-us-benchmark
description: Re-run our top 3 on the 26 synthetic benchmark cases after data or recommender changes, judge new items, score a new version (v8, v9...) against the fixed Unite Us lists, and update the write-ups. Use after a services or recommender PR merges.
---

# Re-score the Unite Us benchmark

Folder: `evals/benchmark_unite_us/`. Read its README (method, v1–v7, caveats) first. The Unite Us side is a manual
browser search done 2026-12-04/05 and is **not** re-run; only our side changes. Never overwrite an earlier
version's files.

## Steps (N = next version; v7 is the latest at PR 25)
1. Make sure main has the data/recommender change merged and tests pass (`run-evals` skill).
2. Our new top 3:
   `python3 evals/benchmark_unite_us/rerun_ours.py ours_top3_vN.json`
3. Build items: `python3 evals/benchmark_unite_us/assemble.py ours_top3_vN.json _vN`
4. Score: `python3 evals/benchmark_unite_us/score.py ours_top3_vN.json _vN`
   - A `KeyError` on `J[(case_id, name)]` means a new item needs a judgment. For each, append to `judgments.py`
     under a `# vN: after PR <n> (head <sha>)` comment: `(N, E, "needs;met", "note")` with N need match 0–2,
     E eligibility 0–2 (rubric in the docstring). Judge from the case facts in `extractions.json` and the record's
     own `eligibility_notes`/source page, not from the tool's label. Re-run step 4.
   - Be strict: a group for a population the case doesn't say the person is in, a site outside its stated service
     area, or homelessness-only help for a housed family is E=0.
5. Compare `results_vN.json` `aggregate` with `results_v7.json`. List every case whose top 3 changed and why.
6. If a pick is wrong, report it as a recommender bug (file + case) rather than tuning the judgment.
7. Update docs in the same PR:
   - `evals/benchmark_unite_us/README.md`: a new `## vN: after PR <n>` section with the comparison table (same rows
     as v7) and what changed.
   - `docs/results.md` history table and `docs/overview.md` headline table if the headline moved.
8. Remind the team that the numbers are still one non-blind rater until the human re-score of `scoring_sheet.md`
   is done.

Metrics to report: core fit per slot, asked needs covered, cases fully covered, items directly matching an asked
need, items the person clearly can't use, contact details, wins/ties/losses vs navigator-picked and vs as-is.
