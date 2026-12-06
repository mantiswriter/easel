# Demo: appointment transcript → top 3 places and a follow-up plan

**Synthetic data only.** Every transcript here is fictional. Never paste a real visit into this demo.

**Live demo:** https://easel-wa.vercel.app
- Username: anything can be typed
- Password: `Easel@2026`
- **Please copy and paste the password** rather than typing it: it is case-sensitive and includes the `@`.

```
python3 web/demo/server.py                # open http://localhost:8765
python3 web/demo/server.py --follow-main  # same, and pull new data from origin/main every 10 minutes
python3 -m unittest discover web/demo/tests
```

**Run it in GitHub Codespaces (no install):** on the repo page, pick this branch, then **Code → Codespaces →
Create codespace**. The demo starts on its own and opens on port 8765 (`.devcontainer/devcontainer.json`). For live
extraction and Google reviews, add `OPENAI_API_KEY` and `GOOGLE_PLACES_API_KEY` as Codespaces secrets
(github.com → Settings → Codespaces → Secrets, and allow this repo). Without them the sample transcripts still work.
To share it, set port 8765's visibility to your organization or public in the Ports tab; it stays up only while the
codespace runs. Log: `/tmp/demo.log`.

**Always-on hosting (Render):** `render.yaml` at the repo root deploys this branch as a web service. In Render,
**New → Blueprint**, pick this repo, and fill in `DEMO_PASSWORD` (visitors type it once, any username) plus the
optional API keys. Every push to the branch redeploys, so new data goes live on its own.

The server restarts itself when the services database, the recommender, the engine or the demo's code changes
on disk, so it always serves what is in the checkout. `--follow-main` keeps the checkout current: every 10 minutes
(`--every` seconds) it fetches `origin/main` and fast-forwards only, so it never merges or touches local edits.
If it can't fast-forward (local commits, or a file you changed), it logs why and keeps the current data. The page
header shows which data it's serving ("Data: 3,746 services, updated Dec 5").

Stdlib Python, no install needed. It reads `data/services/out/services.json` and the run 3 engine from
`evals/persona_experiment/v3/`, so run it on a checkout that has PRs 6, 10, 11 and 12 (or this branch).

## The flow

1. **Visit transcript.** A recorded clinician–patient visit (ambient listening). Pick `DEMO-01` (Tacoma, Spanish
   interpreter, 24 weeks pregnant) or any of the 26 benchmark visits from PR 12.
2. **Navigator confirms.** Claude drafts the survey v3 intake. Every answer carries the exact words it came from,
   checked by substring match; a paraphrased quote is thrown away and the field is flagged. Estimated, inferred,
   sensitive and not-discussed answers are yellow and must be ticked before eligibility runs. Click a quote to see
   it in the transcript.
   - **Key-question nudges** (`nudges.py`): a card above the table lists the 5 key questions the visit left empty
     (priorities, current help, home/food/rides, work, income). `declined` ("prefers not to say") is an answer and
     never triggers one. Each nudge shows one whole transcript sentence found by a fixed keyword list (an exact
     substring, or "Not mentioned in the visit"), the question to ask, why it matters, and "Decides N of her
     programs" from the engine's `missing` lists (hidden when N is 0). Buttons: Add answer, Prefers not to say,
     Ask at follow-up (adds a dated "Ask:" task to step 5), More context.
   - **Visit summary** tab (`summary.py`): a note built only from confirmed answers, no AI. Each line can show its
     exact quote in the transcript; Copy gives plain text.
3. **Eligibility.** The deterministic rules engine (`engine_v3.py`, no AI) sorts all 19 programs into eligible now,
   later, missing info and not eligible. Each card shows the engine's reason, its rule ids and the official source
   each cites. The top 3 next steps follow the needs the client asked for.
4. **Top 3 places.** `data/services/recommend.py` picks nearby sites with access burden badges. Badges only show
   what a source confirms; unknowns are struck through, never assumed. Needs the 3 places don't cover are listed.
5. **Follow-up plan.** Dated navigator tasks from the engine (ask missing questions, Paid Leave claim prep, add
   baby to Apple Health, re-screen after birth) plus a 7-day "did they reach it?" call per referral, and a plain
   text for the client.

## Where AI is used

Only step 2's draft. Two modes:

- **Saved** (default, offline): the bundled transcripts use saved extractions (`samples/DEMO-01.json` and
  `evals/benchmark_unite_us/cases_src.py`). Any edit to the transcript needs live mode.
- **Live**: `pip install anthropic`, then `ant auth login` (or set `ANTHROPIC_API_KEY`), restart the server and
  tick "Use Claude live". Uses `claude-opus-5-5` with a JSON schema (`extract.py`); set `DEMO_MODEL` to change it.
- **Live with OpenAI**: `pip install openai`, set `OPENAI_API_KEY`, restart the server and tick "Use OpenAI live".
  Uses `gpt-6.2-sol` with a strict JSON schema; `DEMO_MODEL` changes it. Claude wins when both are set up;
  `DEMO_PROVIDER=openai` (or `anthropic`) forces one. The verbatim-quote check is the same for both.

Eligibility, ranking and dates never call a model.

## Files

| File | What |
|---|---|
| `server.py` | Stdlib HTTP server and JSON API (`/api/samples`, `/api/fields`, `/api/extract`, `/api/plan`, `/api/review`) |
| `extract.py` | Transcript → fields (saved or live) and the verbatim-quote check |
| `fields.py` | The intake fields and value codes (survey v3 question text is read from `survey_v3.json`) |
| `pipeline.py` | Confirmed fields → engine results, top 3 steps, top 3 sites, follow-up schedule |
| `nudges.py` | Key questions the visit didn't cover (step 2), and their follow-up tasks |
| `summary.py` | Note-style visit summary from confirmed answers (step 2) |
| `static/index.html` | The five-step page (DM Sans and Instrument Serif from Google Fonts, system fallbacks offline) |
| `samples/DEMO-01.json` | The demo visit, with its saved extraction |
| `samples/easel/EASEL-0*.json` | The team's 6 synthetic EASEL test cases: the only transcripts in the dropdown. Conversation only; the case's variables table is kept as `expected` (never sent to the model). Each has a saved draft from a live run, so it runs offline |
| `tests/test_demo.py` | Quote check, all 27 samples end to end, demo case expectations |
| `tests/test_nudges.py` | Nudge shows when empty, never when declined, counts from the plan, every quote verbatim |

## Known limits

- Rule citations link to the source document and rule id. Verbatim rule quotes come with the Lane A extraction
  rules, which aren't merged yet.
- The engine and recommender are still the Lane D prototypes under `evals/` and `data/services/`; this page will
  switch to `POST /eligibility` once Lane B ships it.
- Most sites still have no hours, so the evening/weekend badge is usually unknown.
