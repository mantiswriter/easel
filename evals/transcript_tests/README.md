# Transcript extraction tests

47 **synthetic** appointment transcripts, each paired with the intake-form answers Claude should pull out of it. Use them
to check extraction on any computer, in a fresh Claude chat, with nothing installed.

Every transcript is fictional, written for testing. No real patients, clinicians or recordings. Never paste real
patient information into these tools.

## Run a test (no install)

1. Open [`compare.html`](compare.html) in a browser. It's one self-contained file and works offline: download it
   (on GitHub: open the file, then the download button) and double-click it.
2. Pick a case and press **Copy prompt + transcript**.
3. Open a **fresh** Claude chat so nothing from earlier chats can help: on claude.ai, an incognito chat, or a new chat
   outside any project with no files attached. Paste and send.
4. Copy Claude's whole reply, paste it into the page, press **Score**.
5. Type your name and setup (model, incognito or not), then **Copy result row for the sheet** and paste it into the
   team's results sheet. The row is tab-separated: date, tester, setup, case, accuracy %, match, wrong, missed, made up,
   quotes not in transcript, fields left out, and the fields that didn't match.

What the result means:

| Result | Meaning |
|---|---|
| match | Same as expected, or another answer we count as right |
| wrong | Claude gave a different value |
| missed | Claude said "not stated", but the transcript says it |
| made up | Claude filled a field the transcript doesn't support. The worst kind of error for us |
| quote NOT in transcript | Claude's evidence isn't word for word from the transcript |

### Without the page

- [`paste/<ID>.txt`](paste/) is the prompt plus the transcript in one block, ready to paste.
- [`expected/<ID>.md`](expected/) is the expected answer for every field, with the evidence and notes, to check by eye.
- [`PROMPT.md`](PROMPT.md) is the prompt on its own. [`CASES.md`](CASES.md) lists every case and what it tests.

### Many replies at once

Save each reply as `<CASE_ID>.txt` in a folder, then:

```
node compare.js expected/expected.json my_replies/            # one CSV row per case
node compare.js expected/expected.json NEW-03 reply.txt       # one case, with every mismatch listed
```

## What the cases cover

- 27 transcripts reused from the demo (`DEMO-01`, PR 14) and the Unite Us benchmark (`AMB-01` to `AMB-26`, PR 12), with
  expected answers rewritten to the transcript-only rules below.
- 20 new ones (`NEW-01` to `NEW-20`): a partner who answers for the client and then a private abuse disclosure, a DV
  shelter, wheelchair and blind clients, a 16-year-old living with a guardian, a self-employed stylist who opted in to
  Paid Leave, Ukrainian (U4U parole), Amharic (green card under 5 years), Mixteco, declined answers, a self-corrected due
  date, biweekly pay, a client not sure she's pregnant, a clinical-only visit where almost everything is "not stated", two clients caring for a relative, a home with mold, mice, no heat and a dead smoke alarm, lead in the water, a job lost for lack of a ride, and a client who wants nothing right now.
- Settings in 37 of Washington's 39 counties (county is only expected where the transcript names a place), 12 languages
  including ASL, pregnant / postpartum / pregnancy ended / not sure, and 7 of the 8 immigration status answers
  (no case yet for a green card held 5+ years).

## How the expected answers are set

- **Transcript only.** A field the transcript doesn't support is "not stated", even if a chart would know it. ZIP and age
  from the chart in the old benchmark are now "not stated".
- "not_sure" only when the client says they don't know; "declined" only when they choose not to answer.
- County is filled when a Washington town or neighborhood in one county is named (Longview means Cowlitz).
- Where a careful person could read the transcript two ways, both are counted right ("Also right" in `expected/<ID>.md`).
  List fields can have optional extras that are fine to include. Due dates count within 14 days, birth dates within 7,
  money within 5%.

The fields include the screening questions added in PR 33 (`financial_strain`, `rent_late_12mo`, `home_problems`,
`followup_preference`, and new help_wanted codes such as `caregiver_support` and `legal_help`).

On 2026-12-05 the form was simplified (see `DECISIONS.md`): pregnancy end date, baby's insurance, hours worked, the
self-employed Paid Leave question and both ride-barrier questions were removed; pay from work and other money became
one `household_income_monthly` (the cases' expected value is their sum); and `transport` is now car, transit or none
(rides from others count as none).

The form still has **no disability or accessibility field** (NEW-02, NEW-10, AMB-22).

## When the form fields change

Two files are the source; everything else is generated.

- `fields.json`: one entry per field (name, label, kind, codes, a hint for Claude). The prompt is built from it.
- `cases/<ID>.json`: the transcript and the expected answers. A field left out of `expected` means "not stated".

After editing either, run:

```
python3 build.py                        # regenerate PROMPT.md, paste/, expected/, compare.html, CASES.md
python3 build.py --rename OLD NEW       # rename a field everywhere, then rebuild
python3 -m unittest discover tests      # cases valid, files current, scorer checks (needs node)
```

- **Removed field:** delete it from `fields.json`; `build.py` lists every case that still has it. Delete those lines.
- **New field:** add it to `fields.json`. Every case starts as "not stated" for it; add a value to the cases whose
  transcript does say it (search the transcripts for the topic).
- **Changed codes:** edit `codes`; `build.py` lists every case value that is no longer a valid code.

`build.py` also checks that every evidence quote is word for word in its transcript.

Field names and codes follow the demo's extraction (`web/demo/fields.py`, survey v3). A few codes there differ from
`docs/intake-fields.md` (for example `health_coverage` vs `health_insurance`, `snap` vs `basic_food`); worth settling
when the fields are finalized.
