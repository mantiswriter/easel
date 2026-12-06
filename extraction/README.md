# Extraction (Lane A)

Ingest + chunk program docs with anchors; LLM extraction to `schema/rule.schema.json`; verify source quotes.

**Status: not built.** Program rules were written by hand into
[`evals/persona_experiment/v3/engine_v3.py`](../evals/persona_experiment/v3/engine_v3.py) from checked official
sources ([`data/SOURCES.md`](../data/SOURCES.md)); they cite source ids, not yet verbatim quotes. The only LLM
extraction in the repo is the demo's intake draft from a visit transcript
([`web/demo/extract.py`](../web/demo/extract.py)), where every answer's quote is checked as an exact substring.
