# Google place IDs for services (Lane D)

A separate table that matches rows in the WA services database to Google place IDs, keyed by
`services.id`, so the demo can show a site's live Google rating and reviews next to a recommendation.
It does not change `services.sqlite`, the recommender or any score.

**Only the place ID is stored.** Google's Places policies allow storing place IDs and nothing else, so
Google's names, addresses, ratings and reviews are used in memory only: to score a match, to show a
reviewer, or to show a navigator at display time. They are never written to disk or committed.
Ratings and reviews never change ranking or eligibility (DECISIONS.md, 2026-12-05).

## Run it

You need a Google Places API (New) key in an environment variable. Never put the key in the repo.

```bash
export GOOGLE_PLACES_API_KEY=...                                 # or: export GOOGLE_PLACES_API_KEY=$(cat /path/outside/repo/key.txt)
python3 data/services/places/match_places.py match               # focus ZIPs 98118, 98003, 98948 (88 sites after PR 52)
python3 data/services/places/match_places.py review --by <initials>   # a person checks every weak match
python3 data/services/places/match_places.py coverage            # live review counts, printed only
python3 data/services/places/match_places.py prune               # after a rebuild removes sites (no key)
python3 -m unittest discover -s data/services/places/tests       # no network
```

Add `--radius-mi 10` to any command to cover sites within 10 miles of each ZIP's center, the area the ZIP-focus
rounds use (DECISIONS.md, round 10). ZIP centers and site points come from `geo/area_centroids.json` exactly as in
`recommend.py`; a site placed only by its county is left out of a radius. In the focus ZIPs that is 726 sites.

`match` skips rows already in the table; add `--refresh` to redo them (a person's `confirmed` and `rejected` answers
are always kept), or `--zips 98118,98003` for others. It saves every 10 lookups and again if Google or the network
fails partway, so paid lookups are never lost; `review` saves after each answer.
It makes one Text Search call per site; `coverage` makes one Place Details call per counted match.
The cloud sandbox can't reach Google, so run these on a laptop.

## Output: `out/place_matches.csv`

| Column | What |
|---|---|
| `service_id` | `services.id` |
| `zip` | The site's ZIP, from our record |
| `place_id` | Google place ID (blank for `no_match` and `rejected`) |
| `name_score` | Our token overlap between our name or org and Google's name, 0 to 1 |
| `distance_m` | Metres between our pin and Google's. Kept only while the row is `needs_review`, since it comes from Google's coordinates, which may be kept 30 days at most; `review` refuses matches older than 30 days |
| `shared_count` | How many of our rows matched the same place |
| `status` | `auto`, `needs_review`, `confirmed`, `rejected` or `no_match` |
| `matched_on`, `reviewed_by`, `review_note` | When it was matched, who checked it, and why |

Each lookup is sorted by the reviewer's rule (Meagan, 2026-12-05). Google's place is "at our address" when its
street number, street name and ZIP (city if we have no ZIP) equal ours, or its pin is within 150 m of our point.
Suite numbers are ignored; a direction (N, S...) must agree when both give one. Google's address is compared in
memory and never written to disk.

| | Names agree (overlap at least half) | Names differ |
|---|---|---|
| **At our address** | `auto` | `needs_review`, with the note "names differ; same address as Google" |
| **Elsewhere** | `needs_review` | `no_match`, place ID not kept |

A Google place that two of our rows share always goes to `needs_review`, whatever the table says.
**Only `auto` and `confirmed` rows are shown to navigators or counted in the writeup's coverage figure.**

Shared places matter: a WIC office inside a health center, or two programs at one address, land on the same
Google listing, and its reviews are about the building's main tenant, not necessarily the program. The
reviewer decides whether the listing really is the site.

## Showing ratings (web/demo/google_places.py)

- The demo fetches live, server-side, with the key from the same environment variable. The key never
  reaches the browser.
- Wherever a rating or review appears, show "Ratings and reviews from Google Maps", each review's author
  name and link, and a link to the listing (`listing_url`). Google requires these attributions.
- The demo page asks `/api/place?service_id=...` for each of the top 3 and draws a reviews panel under the card.
- No match, no key or no network shows nothing. Nothing is never a low score.
