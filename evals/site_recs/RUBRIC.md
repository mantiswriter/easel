# Scoring rubric for site recommendations

The rubric used to score a person's top 3 recommended sites. It applies to our picks and to any comparison list,
for example the Unite Us benchmark in `evals/benchmark_unite_us`.
Code: `evals/benchmark_unite_us/score.py` (benchmark) and `evals/site_recs/edge_cases/score_ours.py` (100 profiles).

## The seven dimensions

Each pick is scored 0, 1 or 2 on each dimension.

| | Dimension | 2 | 1 | 0 | How it's set |
|---|---|---|---|---|---|
| **N** | Need match | Directly gives help for a need the person asked for (a food bank for food) | Related or partial: helps them apply or refers on (a hotline), or meets only a need their screening answers raised | Meets none of their needs | Rater judgment in the benchmark; rule-based proxy on the 100 profiles |
| **E** | Eligibility | The person very likely qualifies | Unclear from what we know | Clearly does not qualify | Rater judgment in the benchmark; rule-based proxy on the 100 profiles |
| **A** | Access | In person within their travel limit, or phone/online | In person within 2x the limit, or distance unknown | Further than 2x the limit | Computed |
| **L** | Language | They speak English, or the listing names their language | The listing names no languages | The listing names languages, but not theirs | Computed |
| **C** | Contact details | Phone, hours and address (or remote) all shown | Two of the three | One or none | Computed |
| **X** | Eligibility shown | Says whether *this person* qualifies, from program rules | States general criteria ("open to anyone", an eligibility text) | Nothing | Computed |
| **S** | Source | Cites a public primary source we checked | Curated directory listing with no primary source | None | Computed |

**Travel limits** (same as the recommender): no transport 5 km, public transit 15 km, rideshare 20 km, car 40 km.
Phone or online services score 2 for access, except 1 for someone with Wi-Fi only or no voice phone and 0 for someone
with no phone or internet. An in-person pick for a phone-only person is capped at 1.

## Headline numbers

- **Core fit per slot** = N + E + A + L + C, out of 10, averaged over the 3 slots (an empty slot counts 0). X and S
  are left out of the headline because they reward features we built on purpose; totals with them (out of 14) are
  reported separately.
- **Asked needs covered**: share of the needs people asked for that at least one of the 3 picks serves.
- **Met directly**: share of asked needs that a pick serves directly (N = 2), not only through a hotline.
- **Fully covered cases**: people for whom every asked need is served.
- **Clearly ineligible picks**: share of picks with E = 0.
- **Win / tie / loss**: per case, which list has the higher core fit per slot. A difference of 0.3 points per slot or less is a tie.

## Rule-based proxies (100 profiles only)

No one has read the 300 picks on the 100 profiles, so N and E come from rules instead of a rater:

- **N:** 2 if the pick meets an asked need directly; 1 if it meets an asked need only through a hotline or
  navigator, or meets a need their screening answers raised; 0 otherwise.
- **E:** 2 if the engine says eligible now or likely fit, or the site is open to anyone; 1 if eligible later,
  needs review or missing info; 0 if not eligible.

The proxies are more generous than a careful rater, because a pick can match the need and still fit poorly. Read
proxy scores as an upper bound.

## How judging works in the benchmark

- N and E were judged from a label-shuffled sheet (`scoring_sheet.md`): the rater could not see which tool made each list.
- Judgments were made against the case facts and the program rules we cite.
- The same listing gets the same score whichever tool returned it.
- The rater was Claude, the same session that ran the searches, so this is not a true blind test. A human second
  rating is recommended before results are shared.

## Limits

- Two dimensions (X and S) favour our design. That is why the headline leaves them out.
- The language score rewards listings that name languages; many good sites name none and score 1.
- Unite Us's terms of service forbid collecting its listings without written consent. Any further comparison
  against it needs that consent first.
