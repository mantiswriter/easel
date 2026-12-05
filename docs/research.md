# User research and competitor landscape

## Navigator / client interviews

- **Who:** 5 people already enrolled in benefits, in **California** (not WA), interviewed by the team with a
  screening protocol.
- **The interview summary is not in the repo**, because it contains names and participant IDs. Only the design
  lessons below are used. Don't add transcripts, notes or names; if you need the summary, ask Isaac.
- **Caveat:** 5 already-enrolled people in another state is a small, biased sample (it can't tell us about people
  who never enrolled). Treat these as design hypotheses.

### What the interviews changed (applied in survey v3 / run 3)
1. **Ask about needs first** ("What would you like help with?"), plus food and housing screens. Needs set the order
   of results; they never decide eligibility.
2. **Waitlists were the biggest barrier and follow-up was valued most**, so "eligible later" became a dated
   navigator follow-up schedule. Too many contacts made families drop off, so contact checks are only for top-3
   programs with a waitlist.
3. **Show fewer results**: top 3 next steps instead of up to 10 programs.
4. **Fill gaps**: housing, child care and transportation programs were added (WCCC, NEMT rides, coordinated entry,
   CYSHCN).
5. **Personas should include the families navigators described**: age 30–42, 3–5 kids, mostly one income, often
   doubled-up, many with a chronic condition (the last 25 run 3 personas).
6. **Screener wording**: align with public validated originals (Hunger Vital Sign, CMS AHC, PRAPARE), not a health
   system's adapted version. PRAPARE items need NACHC to be notified before use, so we wrote our own housing and
   transport items.

## Competitor landscape

| Tool | What it is | Relation to us |
|---|---|---|
| **Unite Us** (Kaiser's public resource directory) | Social care referral network; lists nearby programs by need | **Our benchmark** (team knows it from Kaiser). Lists programs, doesn't check this person's eligibility |
| **findhelp** | Directory used inside Epic; KLAS #1 in social needs; used by WA Medicaid plans | Considered as benchmark; not run |
| **WA 211 / Help Me Grow WA (WithinReach)** | State resource line and directory | Closest competitor and best partner; data can't be reused (terms) |
| Washington Connection, state screeners, PolicyEngine | Benefit screeners / rules-as-code | Possible answer keys for checking our rules |

**Our difference:** a dated "now and later" answer for this person, with the source text behind each rule,
eligibility-filtered top 3 places, access burden badges, and a follow-up plan for the navigator.

### Context numbers from the competitor research (verify before using in a pitch)
These were gathered by a research thread on 2026-12-04 and checked against their sources there; the sources are in
the competitive landscape page Isaac holds (a Claude artifact, private to him), not in this repo.
- About **50.6%** of WIC-eligible pregnant women in WA get WIC.
- Medicaid pays for about **34.7%** of WA births.
- **82%** of WA pregnancy-related deaths were judged preventable; nearly half happened 43 days to a year after birth.
- Basic Food already reaches nearly everyone eligible, so food assistance take-up is **not** the gap to pitch.

## Ambient listening (product framing)

Isaac's framing: the input is a recording of the clinic visit between patient and clinician, plus EHR, public
resources and community feedback. Claude's role: analyze the conversation, populate the form, find available
resources, narrow by exclusion criteria, characterize resources. In our build, Claude only drafts the form (with
verbatim quotes and a navigator confirmation step); finding, narrowing and characterizing are deterministic code
over checked data. Real recordings need consent and HIPAA handling, so everything here is synthetic.
