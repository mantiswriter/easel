"""Live Google rating and reviews for a recommended site, fetched server-side at display time.

- The key is read only from the GOOGLE_PLACES_API_KEY environment variable on the server. It is never
  sent to the browser, logged or written to disk.
- Only rows whose match is `auto` or `confirmed` in data/services/places/out/place_matches.csv are
  looked up. Weak matches (`needs_review`) are never shown.
- Nothing from Google is cached or stored (Google's Places policies allow storing the place ID only).
- Every result carries Google's attribution, each review author's attribution and a link to the
  listing, which the page must show wherever a rating or review appears.
- Ratings and reviews are for the navigator to read. They never change ranking or eligibility.

    summary = place_summary("hrsa_health_centers:BPS-H80-005436")   # None if no counted match or no key
"""
from __future__ import annotations

import csv
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

MATCHES = Path(__file__).resolve().parents[2] / "data" / "services" / "places" / "out" / "place_matches.csv"
COUNTED = ("auto", "confirmed")
DETAILS_URL = "https://places.googleapis.com/v1/places/{}"
FIELD_MASK = "id,rating,userRatingCount,reviews,googleMapsUri"
ATTRIBUTION = "Ratings and reviews from Google Maps"
MAX_REVIEWS = 5


def counted_place_ids(path: Path = MATCHES) -> dict:
    """service_id -> place_id, for matches a navigator may see."""
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as f:
        return {r["service_id"]: r["place_id"] for r in csv.DictReader(f)
                if r.get("status") in COUNTED and r.get("place_id")}


def _fetch(place_id: str, key: str) -> dict:
    req = urllib.request.Request(DETAILS_URL.format(place_id), headers={
        "X-Goog-Api-Key": key, "X-Goog-FieldMask": FIELD_MASK})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)


def shape(raw: dict) -> dict:
    """Keep what the page shows, with every attribution Google requires."""
    reviews = []
    for rv in (raw.get("reviews") or [])[:MAX_REVIEWS]:
        author = rv.get("authorAttribution") or {}
        reviews.append({
            "rating": rv.get("rating"),
            "text": ((rv.get("text") or rv.get("originalText") or {}).get("text") or ""),
            "when": rv.get("relativePublishTimeDescription"),
            "author": author.get("displayName"),
            "author_url": author.get("uri"),
            "author_photo": author.get("photoUri"),
            "review_url": rv.get("googleMapsUri"),
        })
    return {
        "rating": raw.get("rating"),
        "rating_count": raw.get("userRatingCount") or 0,
        "reviews": reviews,
        "listing_url": raw.get("googleMapsUri"),
        "attribution": ATTRIBUTION,
        "note": "Shown for reading only. Reviews do not change the ranking.",
    }


def place_summary(service_id: str, key: str | None = None, fetch=_fetch, matches: dict | None = None) -> dict | None:
    """Live rating and reviews for one service, or None when there is no counted match, no key,
    or Google can't be reached. None means 'show nothing', never 'rank lower'."""
    key = key if key is not None else os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
    place_id = (matches if matches is not None else counted_place_ids()).get(service_id)
    if not key or not place_id:
        return None
    try:
        return shape(fetch(place_id, key))
    except (urllib.error.URLError, OSError, ValueError):
        return None
