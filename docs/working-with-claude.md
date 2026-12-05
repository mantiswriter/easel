# Working on this repo with your own Claude session

## Setup (5 minutes)

```bash
git clone https://github.com/mantiswriter/eligibility-navigator.git
cd eligibility-navigator
git checkout main && git pull
python3 -m unittest discover -s data/services/tests   # should say OK
```

Open Claude Code in the repo folder. It reads `CLAUDE.md` automatically, and the skills in `.claude/skills/` show
up as `/data-check`, `/add-service-resource`, `/rebuild-services-db`, `/run-evals`,
`/rescore-unite-us-benchmark`, `/add-program` and `/run-demo`.

## Good first prompts

- "Read CLAUDE.md and docs/README.md, then give me a 5-minute tour of this project and what's left to do in my lane (Lane B)."
- "Why don't we use 211 data? Cite the file."
- "What are the latest benchmark numbers vs Unite Us, and what are the caveats?"
- "Run the demo and walk me through DEMO-01."
- "Use /data-check on https://example.org/program-page and tell me if it passes."
- "Add <organization> to the services database using /add-service-resource."
- "Round 4 (PR 25) merged after v7: re-score the benchmark as v8 with /rescore-unite-us-benchmark."
- "Port engine_v3.py into /engine behind POST /eligibility per docs/api.md." (Lane B)

## Habits that keep four Claude sessions from colliding

- One lane, one branch (`<lane>/<short-task>`), small PRs, merge often. Never push to `main`.
- Check `docs/status.md` first for open PRs and other branches touching the same files.
- Shared files (`schema/`, `docs/`, `CLAUDE.md`, `DECISIONS.md`, `.claude/skills/`) change only by PR that says who it
  affects; log the decision in `DECISIONS.md`.
- Generated files: don't hand-edit `data/services/SOURCES.md` or `out/`; rebuild instead. Benchmark `*_vN` files are
  history: add a new version, don't overwrite an old one.
- When numbers change, update `docs/results.md` and `docs/status.md` in the same PR.
- Ask Claude to cite the file for any number or claim. If it can't, treat the answer as unverified.

## Things Claude must not do here

- Pull or copy data from 211, the DOH resource search, Northwest Harvest's map, or review sites.
- Add real people's data: real transcripts, referrals, interview notes, names.
- Call an LLM from the engine or recommender.
- Guess a service's hours, fees, languages or identity fit.
