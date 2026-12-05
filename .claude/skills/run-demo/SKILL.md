---
name: run-demo
description: Start and walk through the demo app (visit transcript to intake, eligibility, top 3 places and follow-up plan), in saved or live Claude extraction mode. Use when asked to run, show, screenshot or test the demo.
---

# Run the demo

```bash
python3 web/demo/server.py              # http://localhost:8765 (stdlib, no install)
python3 -m unittest discover web/demo/tests
```

Synthetic transcripts only. Never paste a real visit.

## Walkthrough (DEMO-01: Tacoma, Spanish interpreter, 24 weeks pregnant)
1. **Transcript**: pick `DEMO-01` or any of the 26 benchmark visits (`AMB-01`...`AMB-26`).
2. **Confirm**: Claude's draft intake; every answer shows the exact transcript words (substring-checked).
   Orange = estimated, inferred, sensitive or not discussed: tick each before continuing.
3. **Eligibility**: `engine_v3.py` sorts 18 programs into now / later / missing info / not eligible with rule ids
   and sources; top 3 next steps follow the needs the client asked for.
4. **Top 3 places**: `recommend.py` with burden badges (only confirmed facts; unknowns struck through) and unmet needs.
5. **Follow-up**: dated navigator tasks, 7-day "did they reach it?" calls and a plain client text.

Talking point: AI is used only in step 2, and the navigator confirms it. Eligibility, ranking and dates are code.

## Live extraction (untested so far)
`pip install anthropic`, then `ant auth login` or set `ANTHROPIC_API_KEY`, restart the server, tick "Use Claude
live". Model `claude-opus-5-5` by default (`DEMO_MODEL` to change). PR 17 adds `web/demo/live_check.py` to compare
live output with the saved extractions; if you run it, record the result in `docs/status.md`.

## Screenshots
Existing ones are in `web/demo/screenshots/`. For new ones, use Playwright against the running server.
