# Project overview

## The problem

A pregnant or postpartum person in Washington may qualify for a dozen programs (Apple Health, WIC, Basic Food,
paid leave, home visiting, child care subsidy, housing help...), each with its own income line, household count,
timing window and paperwork. Many qualify for more than they get: about half of WIC-eligible pregnant women in
Washington are not on WIC (figure from the team's competitor research; see `research.md`). Resource directories
list programs near you but don't tell you whether **this person** qualifies, now or later, or why.

## Who it's for

**Clinicians and social workers** (care navigators) working with a pregnant or postpartum client. The client is
not the main user for now (Isaac, 2026-12-04; may be revised).

## What we built

1. **Needs-first intake survey (v3).** Opens with consent and "What would you like help with?", then asks only the
   questions that can change a result (skip logic). Every question has "why we ask" and "Prefer not to answer".
   Includes the Hunger Vital Sign food screen and a doubled-up housing option.
2. **Deterministic rules engine** for 19 WA programs. Each result is one of: eligible now, eligible later (with a
   date), likely fit (contact to confirm), missing info, declined, needs review, not eligible. Every result carries
   rule ids and the official source each rule cites. **No LLM decides eligibility.**
3. **WA services database**: 3,746 places in all 39 counties (79 resource types, audited row by row against
   each organization's own site in rounds 24 to 33), built only from sources that passed our data check,
   each row linked to its source. No 211 data.
4. **Top-3 recommender**: ranks nearby places by the needs the person asked for, eligibility, distance vs. their
   travel limit, language and fit, and access burden. A site is excluded only when the engine says the person is
   clearly not eligible for everything it offers, and the reason cites the rule.
5. **Follow-up plan**: dated navigator tasks (ask the missing questions, prepare the paid leave claim 30 days before
   the due date, add the baby to Apple Health, re-screen after birth, a 7-day "did they reach it?" call).
6. **Demo app** (`web/demo/`): a synthetic recorded visit (ambient listening) → Claude drafts the intake with a
   verbatim quote for every answer → the navigator confirms → eligibility → top 3 places → follow-up plan.
   Claude is used **only** for the draft in step 2, and every quote is checked as an exact substring.

## Pitch in one paragraph

Directories tell you what exists; we tell the navigator what **this** client qualifies for now and later, why, with
the source text, and the three best places to go, with a follow-up plan. On 26 synthetic clinic visits our top 3
covered **98%** of the needs the patient asked for against **83%** for a navigator picking from Unite Us (Kaiser's
resource directory), and only **1%** of our picks were things the person clearly can't use against **41%** of
Unite Us's first results.

## Headline results (benchmark v7, 2026-12-05)

| | Ours | Unite Us as-is | Unite Us navigator-picked |
|---|---|---|---|
| Core fit per slot (/10) | **8.22** | 6.40 | 6.87 |
| Asked needs covered by the top 3 | **98%** | 52% | 83% |
| Cases with every asked need covered (of 26) | **25** | 6 | 16 |
| Items that directly match an asked need ("exact match") | 77% | 42% | **88%** |
| Items the person clearly can't use | **1%** | 41% | 3% |
| Case wins / ties / losses vs navigator-picked | 16 / 4 / 6 | | |

**Read the caveats before quoting these** (`results.md`): Claude ran and scored both tools, and a human blind
re-score is still pending. v7 was scored on 2026-12-05, before the data audit; it has not been re-scored since.

## Where things are shared outside the repo

- Results summary page (Claude artifact, private to Isaac until he shares it):
  https://claude.ai/artifact/SoaB89kt3qx1gpbyhwgmH9
- Results deck: [`docs/presentation/navigator_results_2026-12-05.pptx`](presentation/navigator_results_2026-12-05.pptx)
  (copy of the project file; it reflects the v7 numbers).
