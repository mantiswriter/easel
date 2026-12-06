# Engine (Lane B)

Deterministic evaluation of approved rules against an intake. No LLM calls here.

**Status: not built as a separate service.** The working engine is the prototype
[`evals/persona_experiment/v3/engine_v3.py`](../evals/persona_experiment/v3/engine_v3.py) (19 programs, each rule
citing a source id). It is what the demo (`web/demo/pipeline.py`), the recommender and every evaluation use. The plan
was to port it here behind `POST /eligibility` ([`docs/api.md`](../docs/api.md)); see
[`docs/status.md`](../docs/status.md).
