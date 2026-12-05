---
name: add-program
description: Add a new benefit program or change an eligibility rule in the deterministic engine (engine_v3.py), with a checked, cited source, then propagate to the recommender, demo and evals. Use when asked to screen for a new program or fix a rule.
---

# Add or change a program rule

The working engine is `evals/persona_experiment/v3/engine_v3.py` (Lane D prototype). If Lane B has shipped
`/engine`, make the change there instead and ask the Lane B owner. No LLM at decision time, ever.

1. **Source first.** Run the `data-check` skill on the official rule source (WAC/CFR, agency eligibility page,
   official income chart). Write down the exact sentence(s) that support each threshold and the date. Add the
   source to `evals/persona_experiment/v3/SOURCES_RUN3.md` and a source id to `SRC` in `engine_v3.py`.
2. **Program key.** Add to `PROGRAMS` (`key: (label, kind)`); kind says government / nonprofit / funding-limited.
3. **Rule function.** Follow existing ones (`wic`, `cyshcn`, `basic_food`): return `R(key, status, rules, note,
   starts, missing, flags)` where `rules` is a list of `(rule_id, source_id)`. Use `missing_info` for unknown inputs
   (`UNKNOWN` values), `likely_fit` for slot/funding-limited or nonprofit programs, `eligible_later` with a
   `starts` date for timing windows, `needs_review` when the rules can't settle it. Respect `declined`.
   Count the household the way that program counts it. Use `border()` to flag near-line incomes.
4. **Wire it in.** Add to `evaluate()`, the needs layer (`needs()` / need mapping), follow-ups if it has dates,
   `client_text` link, and any new intake field to `survey_v3.json` (with "why we ask" and "Prefer not to answer")
   and `docs/intake-fields.md` (shared contract: PR + `DECISIONS.md` entry).
5. **Recommender / data.** If places deliver it, link services with `programs: key:delivers` and check
   `recommend.py` exclusion logic and `TAG_NEEDS`. Update `web/demo/fields.py` if the demo needs the field.
6. **Test.** Run the `run-evals` skill: `run_v3.py` (note the new hash and changed counts), edge cases, demo tests.
   Add an edge-case profile in `evals/site_recs/edge_cases/personas_src.py` that exercises the new rule.
7. **Document.** Update `evals/persona_experiment/FINDINGS.md` if results moved, and `docs/glossary.md`.
