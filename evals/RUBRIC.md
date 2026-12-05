# Scoring rubric for recommended sites

This rubric scores a top-3 list of recommended sites (services) for one person. It is the rubric used in
`evals/benchmark_unite_us/`. The computed parts are implemented in `evals/benchmark_unite_us/score.py`, and the
rater's judgments are in `evals/benchmark_unite_us/judgments.py`. It can score any tool's list: ours, another
directory's, or a navigator's.

All cases and profiles are SYNTHETIC.

## Unit of scoring

- A **case** is one person (a synthetic profile or visit transcript).
- Each tool gives up to **3 items** (slots) per case.
- Each item is scored on **7 dimensions**, each worth 0, 1 or 2 points.
- An empty slot scores 0 on everything.

## The 7 dimensions

| Code | Dimension | How it is scored | 2 | 1 | 0 |
|---|---|---|---|---|---|
| **N** | Need match | Rater judgment | Directly serves a need the person asked for | Related or partial, or serves only a screened (not asked) need | Does not serve their needs |
| **E** | Eligibility | Rater judgment | The person very likely qualifies | Unclear from what is known | The person clearly does not qualify (for example a seniors-only, veterans-only or income-capped program they fail) |
| **A** | Access | Computed | Within the travel limit, or a phone/remote service | Within 2x the travel limit, or distance unknown | Farther than 2x the travel limit |
| **L** | Language | Computed | The person speaks English, or the listing names the person's language | The listing names no languages | The listing names languages that leave out the person's |
| **C** | Contact details | Computed | Phone, hours and an address (or remote) all shown | 2 of the 3 shown | 1 or none shown |
| **X** | Eligibility shown | Computed | Says whether *this person* qualifies, from program rules | States general criteria only ("open to anyone", or an eligibility text) | Nothing about eligibility |
| **S** | Source | Computed | Cites a public primary source we checked | Directory listing with no primary source shown | No source |

### Access details

- Travel limit by how the person gets around (the same limits the recommender uses):

  | Transport | Limit |
  |---|---|
  | none | 5 km |
  | public transit | 15 km |
  | rideshare | 20 km |
  | car | 40 km |
  | not stated | 15 km |

- Phone or remote services score 2, except:
  - 1 if the person has Wi-Fi only or no voice phone;
  - 0 if the person has no phone and no internet.
- If the person can only use the phone, an in-person item is capped at 1.
- Distance is from the person's ZIP centroid (ours) or as shown on the listing (other tools; miles converted to km).

### Language details

- Matching is on the language name in the listing: "Chinese" also matches Mandarin, "Russian" also matches
  Ukrainian, and Dari also matches Persian or Farsi.
- A person who reads English but needs ASL for live contact is scored on ASL.
- Note: L gives 1 for "no languages listed", which is milder than 0 for "languages listed without theirs". This
  favours sources that list fewer languages; read L scores with that in mind.

## Scores per item and per case

| Score | Formula | Max | Use |
|---|---|---|---|
| **Core fit** | N + E + A + L + C | 10 | **Headline.** Leaves out X and S, the two features we built on purpose. |
| Total | N + E + A + L + C + X + S | 14 | Reported too, but favours our design. |
| Core fit per slot | Sum of the case's core fit / 3 | 10 | Empty slots count as 0. |
| Core fit per filled item | Mean core fit of the items given | 10 | Ignores empty slots. |

## Aggregate metrics (per tool)

| Metric | Definition |
|---|---|
| Core fit per slot | Sum of core fit over all items / (3 x number of cases) |
| Core fit per filled item | Mean core fit over the items given |
| Empty slots | 3 x cases minus items given |
| Items the person very likely qualifies for | Share of items with E = 2 |
| Items the person clearly does not qualify for | Share of items with E = 0 |
| Items that directly match an asked need | Share of items with N = 2 |
| Good fit | Share of items with N = 2 and E = 2 |
| Asked needs covered | Asked needs served by at least one of the case's items / all asked needs (needs recorded by the rater per item) |
| Cases with every asked need covered | Cases where all asked needs are served |
| Mean of each dimension | Mean N, E, A, L, C, X, S over items |

## Comparing two tools case by case

- Compare **core fit per slot** for each case.
- A difference of 0.3 points or less is a **tie**; otherwise the higher score **wins**.
- Report wins, ties and losses.

## Judging N and E (rater guide)

- Judge against the person's facts (needs asked and screened, pregnancy status, household, income, insurance,
  immigration status, county, language, transport) and, for eligibility, the program's own stated rules.
- The same listing gets the same N and E whichever tool returned it.
- For each item, record which asked needs it **substantively** serves. A statewide hotline that only refers you
  on gets N = 1 and serves no asked need.
- Write a short note when the score is not obvious.
- Judge from a **label-shuffled sheet**: lists in random order per case, with fields that reveal the tool left out.

## Known limits

- **One rater, not blind.** So far N and E were judged by Claude, which also ran the searches. A human second
  rating is needed before the numbers go in front of anyone outside the team.
- **X and S favour our design**, which is why the headline is core fit without them.
- **Synthetic cases written by the same team** may favour needs our data covers.
- **Other directories' terms.** Scoring another tool needs its listings. Check the tool's terms of service first:
  Unite Us's terms forbid collecting its site materials without written consent and say the site is for personal
  use only.
