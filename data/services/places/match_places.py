"""Match WA services rows to Google place IDs (separate table, keyed by service id).

Only the place ID is stored, with our own match scores and a human review status. Google's Places
policies allow storing place IDs and nothing else, so names, addresses, ratings and reviews from
Google are used only in memory (to score a match, or to show a reviewer) and never written to disk.
Ratings and reviews are fetched live at display time (web/demo/google_places.py) and never affect
ranking.

The key comes only from the GOOGLE_PLACES_API_KEY environment variable. Never commit it.

    export GOOGLE_PLACES_API_KEY=...                      # Places API (New) key
    python3 data/services/places/match_places.py match              # sites in the focus ZIPs (default)
    python3 data/services/places/match_places.py match --radius-mi 10   # sites within 10 miles of each focus ZIP
    python3 data/services/places/match_places.py match --zips 98118
    python3 data/services/places/match_places.py review --by MB     # check weak matches by hand
    python3 data/services/places/match_places.py coverage           # live review counts, printed only
    python3 data/services/places/match_places.py redo --by MB --find ichs   # undo answers, ask again
    python3 data/services/places/match_places.py prune              # drop rows for deleted service ids (no key)
    python3 -m unittest discover -s data/services/places/tests      # no network

Statuses in out/place_matches.csv:
    auto          the place is at our address (same street address, or pin within 150 m), the names agree,
                  and no other row got it
    needs_review  only one of name and address agrees, or the place is shared: a person checks it (`review`)
    confirmed     a person checked a weak match and said it is this site
    rejected      a person said it is not this site (place_id cleared)
    no_match      Google returned nothing, or a different name at a different address (place_id cleared)
Only `auto` and `confirmed` rows count toward coverage or are shown to navigators.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVICES_JSON = HERE.parent / "out" / "services.json"
CENTROIDS = HERE.parent / "geo" / "area_centroids.json"   # same frozen points recommend.py uses
OUT = HERE / "out" / "place_matches.csv"
FOCUS_ZIPS = ("98118", "98003", "98948")
FIELDS = ["service_id", "zip", "place_id", "name_score", "distance_m", "shared_count",
          "status", "matched_on", "reviewed_by", "review_note"]
COUNTED = ("auto", "confirmed")

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
DETAILS_URL = "https://places.googleapis.com/v1/places/{}"
AUTO_MAX_M = 150
AUTO_MIN_NAME = 0.5

STOP = {"the", "of", "and", "at", "inc", "llc", "a", "for", "in", "wa", "washington", "-", "&"}


def tokens(s: str) -> set:
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())
    return {t for t in s.split() if t not in STOP}


def name_score(ours: list, theirs: str) -> float:
    """Best token overlap between Google's name and any of our names (name, org), 0 to 1.
    Overlap is measured against the shorter name, so 'ICHS Holly Park' vs a longer listing still scores."""
    g = tokens(theirs)
    best = 0.0
    for n in ours:
        t = tokens(n)
        if t and g:
            best = max(best, len(t & g) / min(len(t), len(g)))
    return round(best, 2)


def meters(a_lat, a_lon, b_lat, b_lon) -> float:
    r = 6371000.0
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    dp, dl = p2 - p1, math.radians(b_lon - a_lon)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


STREET_ABBR = {"street": "st", "avenue": "ave", "av": "ave", "road": "rd", "boulevard": "blvd", "drive": "dr",
               "place": "pl", "court": "ct", "lane": "ln", "way": "way", "highway": "hwy", "parkway": "pkwy",
               "circle": "cir", "terrace": "ter", "square": "sq", "loop": "loop", "trail": "trl"}
STREET_TYPES = set(STREET_ABBR.values())
DIRS = {"north": "n", "south": "s", "east": "e", "west": "w", "northeast": "ne", "northwest": "nw",
        "southeast": "se", "southwest": "sw"}
UNIT_WORDS = {"suite", "ste", "unit", "apt", "bldg", "building", "room", "rm", "floor", "fl"}


def street_key(addr: str):
    """(street number, street-name words, direction words) of a street line, or None.
    '33710 9th Ave S. Suite 1' and '33710 9th Ave S #1' give the same key. Suite and unit are ignored."""
    line = (addr or "").split(",")[0].lower().replace("#", " # ")
    words = re.sub(r"[^a-z0-9/# ]", " ", line).split()
    for i, w in enumerate(words):
        if re.fullmatch(r"\d+[a-z]?", w) and i + 1 < len(words):
            name, dirs = set(), set()
            for t in words[i + 1:]:
                if t in UNIT_WORDS or t == "#":
                    break
                t = DIRS.get(t, STREET_ABBR.get(t, t))
                if t in DIRS.values():
                    dirs.add(t)
                elif t not in STREET_TYPES and t != "1/2":
                    name.add(t)
            return (w, frozenset(name), frozenset(dirs)) if name else None
    return None


def address_match(s: dict, formatted: str) -> bool:
    """True when Google's address has our street number, street name and ZIP (or city, if we have no ZIP).
    Directions must agree when both give one. Google's address is compared in memory and never stored."""
    ours, theirs = street_key(s.get("address")), street_key(formatted)
    if not ours or not theirs or ours[0] != theirs[0] or ours[1] != theirs[1]:
        return False
    if ours[2] and theirs[2] and ours[2] != theirs[2]:
        return False
    place = (s.get("zip") or "").strip() or (s.get("city") or "").strip()
    return bool(place) and place.lower() in (formatted or "").lower()


def classify(name_s: float, dist_m, shared: int, same_address: bool = False) -> str:
    """The reviewer's rule (MB, 2026-12-05). The place is "at our address" when Google's street address equals
    ours or its pin is within 150 m of our point.
        at our address, names agree          -> auto
        at our address, names differ         -> needs_review (review_note says why)
        elsewhere,      names agree          -> needs_review
        elsewhere,      names differ         -> no_match (place_id cleared)
    A place two of our rows share always goes to a person."""
    at_address = same_address or (dist_m is not None and dist_m <= AUTO_MAX_M)
    names_agree = name_s >= AUTO_MIN_NAME
    if at_address:
        return "auto" if names_agree and shared <= 1 else "needs_review"
    return "needs_review" if names_agree else "no_match"


def api_key() -> str:
    key = os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
    if not key:
        sys.exit("Set GOOGLE_PLACES_API_KEY first (see README). The key is never read from the repo.")
    return key


def _call(req: urllib.request.Request) -> dict:
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        body = body.replace(req.get_header("X-goog-api-key") or "\0", "[key]")
        sys.exit(f"Google refused the request (HTTP {e.code}): {body[:1500]}")
    except (urllib.error.URLError, OSError) as e:
        sys.exit(f"Could not reach Google ({getattr(e, 'reason', e)}). Check your internet connection and run "
                 "the same command again; every answer and lookup so far is saved.")


def search(key: str, query: str, lat=None, lon=None) -> dict | None:
    body = {"textQuery": query, "maxResultCount": 1}
    if lat is not None and lon is not None:
        body["locationBias"] = {"circle": {"center": {"latitude": lat, "longitude": lon}, "radius": 500.0}}
    req = urllib.request.Request(SEARCH_URL, data=json.dumps(body).encode(), method="POST", headers={
        "Content-Type": "application/json", "X-Goog-Api-Key": key,
        "X-Goog-FieldMask": "places.id,places.displayName,places.location,places.formattedAddress"})
    places = _call(req).get("places") or []
    return places[0] if places else None


def details(key: str, place_id: str, fields: str) -> dict:
    req = urllib.request.Request(DETAILS_URL.format(place_id), headers={
        "X-Goog-Api-Key": key, "X-Goog-FieldMask": fields})
    return _call(req)


class Locator:
    """Where a ZIP's center and a site are, the way recommend.Places(frozen=True) does it: the site's own point,
    else the mean point of its ZIP, else of its city. Sites placed only by county are left out of a radius,
    since a county midpoint says nothing about how far the site is."""

    def __init__(self, services):
        z, c = {}, {}
        for s in services:
            if s.get("lat") is not None and s.get("lon") is not None:
                if s.get("zip"):
                    z.setdefault(s["zip"], []).append((s["lat"], s["lon"]))
                if s.get("city"):
                    c.setdefault(s["city"].lower(), []).append((s["lat"], s["lon"]))
        mean = lambda pts: (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))  # noqa: E731
        self.zip = {k: mean(v) for k, v in z.items()}
        self.city = {k: mean(v) for k, v in c.items()}
        if CENTROIDS.exists():
            base = json.loads(CENTROIDS.read_text(encoding="utf-8"))
            self.zip.update({k: tuple(v) for k, v in base.get("zip", {}).items()})
            self.city.update({k: tuple(v) for k, v in base.get("city", {}).items()})

    def site(self, s):
        if s.get("lat") is not None and s.get("lon") is not None:
            return (s["lat"], s["lon"])
        return self.zip.get(s.get("zip")) or self.city.get((s.get("city") or "").lower())


def areas(services, zips, radius_mi=None) -> dict:
    """zip -> ids of sites with a street address in that ZIP, or within radius_mi of the ZIP's center."""
    sites = [s for s in services if (s.get("address") or "").strip()]
    if radius_mi is None:
        return {z: {s["id"] for s in sites if s.get("zip") == z} for z in zips}
    loc, limit = Locator(services), radius_mi * 1609.344
    out = {}
    for z in zips:
        home = loc.zip.get(z)
        out[z] = set() if home is None else {
            s["id"] for s in sites if (p := loc.site(s)) and meters(home[0], home[1], p[0], p[1]) <= limit}
    return out


def load_services(zips, radius_mi=None) -> list:
    rows = json.loads(SERVICES_JSON.read_text(encoding="utf-8"))
    ids = set().union(*areas(rows, zips, radius_mi).values()) if zips else set()
    return [r for r in rows if r["id"] in ids]


def read_matches() -> dict:
    if not OUT.exists():
        return {}
    with OUT.open(encoding="utf-8", newline="") as f:
        return {r["service_id"]: r for r in csv.DictReader(f)}


def write_matches(rows: dict) -> None:
    OUT.parent.mkdir(exist_ok=True)
    counts = Counter(r["place_id"] for r in rows.values() if r["place_id"])
    for r in rows.values():
        r["shared_count"] = str(counts[r["place_id"]]) if r["place_id"] else "0"
        if r["status"] == "auto" and counts[r["place_id"]] > 1:
            r["status"] = "needs_review"   # two of our rows on one Google place: a person decides
        if r["status"] != "needs_review":
            # distance_m comes from Google's coordinates, which may be kept 30 days at most. Keep it only
            # while a person still needs it to review the match (matched_on dates it).
            r["distance_m"] = ""
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for k in sorted(rows):
            w.writerow({c: rows[k].get(c, "") for c in FIELDS})


REVIEWED = ("confirmed", "rejected")
SAVE_EVERY = 10


def todo_for(sites: list, rows: dict, refresh: bool) -> list:
    """Sites to look up. --refresh redoes earlier lookups but never a person's confirmed/rejected answer."""
    return [s for s in sites
            if s["id"] not in rows or (refresh and rows[s["id"]]["status"] not in REVIEWED)]


def match(args) -> None:
    key = api_key()
    rows = read_matches()
    todo = todo_for(load_services(args.zips, args.radius_mi), rows, args.refresh)
    today = date.today().isoformat()
    try:
        for i, s in enumerate(todo, 1):
            query = f"{s['name']}, {s['address']}, {s.get('city') or ''} WA {s.get('zip') or ''}"
            p = search(key, query, s.get("lat"), s.get("lon"))
            row = {"service_id": s["id"], "zip": s.get("zip") or "", "matched_on": today, "reviewed_by": "", "review_note": ""}
            if not p:
                row.update(place_id="", name_score="", distance_m="", status="no_match")
            else:
                ns = name_score([s.get("name"), s.get("org")], (p.get("displayName") or {}).get("text", ""))
                loc = p.get("location") or {}
                dist = (round(meters(s["lat"], s["lon"], loc["latitude"], loc["longitude"]))
                        if s.get("lat") is not None and loc else None)
                same = address_match(s, p.get("formattedAddress", ""))
                status = classify(ns, dist, 1, same)
                row.update(place_id=p["id"], name_score=str(ns), distance_m="" if dist is None else str(dist),
                           status=status)
                if status == "no_match":
                    row.update(place_id="", distance_m="", review_note="Google's result: different name and address")
                elif same and ns < AUTO_MIN_NAME:
                    row["review_note"] = "names differ; same address as Google"
            rows[s["id"]] = row
            print(f"[{i}/{len(todo)}] {row['status']:<12} {s['name'][:60]}")
            if i % SAVE_EVERY == 0:
                write_matches(rows)
            time.sleep(0.1)
    finally:  # a Google error or a dropped connection keeps every lookup already paid for
        write_matches(rows)
    summary(rows, args)


def review(args) -> None:
    if not args.by:
        sys.exit("Say who is reviewing: --by <initials>")
    key = api_key()
    rows = read_matches()
    svc = {s["id"]: s for s in json.loads(SERVICES_JSON.read_text(encoding="utf-8"))}
    scope = {s["id"] for s in load_services(args.zips, args.radius_mi)}
    todo = [r for r in rows.values() if r["status"] == "needs_review" and r["service_id"] in scope]
    print(f"{len(todo)} weak matches to check, on {len({r['place_id'] for r in todo})} Google listings.\n")
    stale = [r["service_id"] for r in todo if (date.today() - date.fromisoformat(r["matched_on"])).days > 30]
    if stale:
        sys.exit(f"{len(stale)} weak matches are over 30 days old (their distances may not be kept that long). "
                 "Run `match --refresh` first; reviewed answers are kept.")
    groups = {}
    for r in todo:   # one question per Google place: rows sharing a listing are answered together
        groups.setdefault(r["place_id"], []).append(r)
    for i, (pid, grp) in enumerate(groups.items(), 1):
        g = details(key, pid, "displayName,formattedAddress,googleMapsUri")
        print(f"=== [{i}/{len(groups)}] GOOGLE LISTING: {(g.get('displayName') or {}).get('text')}")
        print(f"    {g.get('formattedAddress')}")
        print(f"    {g.get('googleMapsUri')}")
        many = len(grp) > 1
        print("    Which of OUR programs are at this listing?" if many else "    Is OUR program at this listing?")
        for j, r in enumerate(grp, 1):
            s = svc.get(r["service_id"], {})
            why = f"  [{r['review_note']}]" if r["review_note"] else ""
            print(f"      {f'{j})' if many else '-'} {s.get('name')} | {s.get('address')}, {s.get('city')} "
                  f"{s.get('zip')}  (name score {r['name_score']}, {r['distance_m'] or '?'} m){why}")
        others = int(grp[0]["shared_count"] or 0) - len(grp)
        if others > 0:
            print(f"    ({others} other program(s) on this listing were answered earlier or are outside these ZIPs)")
        ask = ("y = all of them, n = none, or the numbers of the ones that are (e.g. 1 3)" if many
               else "y = yes, n = no")
        a = input(f"    {ask}; s skip, q quit. A note can follow: ").strip()
        word, _, note = a.partition(" ")
        word = word.lower()
        if word == "q":
            break
        picks = None
        if word in ("y", "n"):
            picks = set(range(1, len(grp) + 1)) if word == "y" else set()
        elif len(grp) > 1 and a and all(x.isdigit() for x in a.replace(",", " ").split()):
            picks, note = {int(x) for x in a.replace(",", " ").split()}, ""
        if picks is None or not picks <= set(range(1, len(grp) + 1)):
            print("Not understood, skipped. It will come up again next time.\n")
            continue
        for j, r in enumerate(grp, 1):
            yes = j in picks
            r["status"] = "confirmed" if yes else "rejected"
            if not yes:
                r["place_id"] = ""
            r["reviewed_by"] = args.by
            r["review_note"] = note.strip()
        write_matches(rows)   # save each answer as it is given
        print()
    write_matches(rows)
    summary(rows, args)


def summary(rows: dict, args) -> None:
    scope = {s["id"] for s in load_services(args.zips, getattr(args, "radius_mi", None))}
    c = Counter(r["status"] for k, r in rows.items() if k in scope)
    c["not_matched_yet"] = len(scope - set(rows))
    print("\nStatus counts:", dict(c))
    print(f"Counted (auto + confirmed): {sum(c[s] for s in COUNTED)}. Waiting for a person: {c['needs_review']}."
          + (f" Not looked up yet: {c['not_matched_yet']} (run match)." if c["not_matched_yet"] else ""))


def coverage(args) -> None:
    """Live review counts for counted matches. Printed only; nothing from Google is saved."""
    key = api_key()
    rows = read_matches()
    services = json.loads(SERVICES_JSON.read_text(encoding="utf-8"))
    by_area = areas(services, args.zips, args.radius_mi)
    every = set().union(*by_area.values())
    total = sum(1 for i in every if (rows.get(i) or {}).get("status") in COUNTED)
    print(f"Checking review counts for {total} matched sites (about {max(1, total // 60)} min)...", flush=True)
    counts, done = {}, 0
    for i in sorted(every):
        r = rows.get(i)
        if r and r["status"] in COUNTED:
            counts[i] = details(key, r["place_id"], "userRatingCount").get("userRatingCount") or 0
            done += 1
            if done % 25 == 0:
                print(f"  {done} done", flush=True)
            time.sleep(0.1)

    def line(label, ids):
        st = Counter((rows.get(i) or {}).get("status", "not_matched_yet") for i in ids)
        n = [counts[i] for i in ids if i in counts]
        print(f"{label:<9}{len(ids):>6}{len(n):>9}{st['needs_review'] + st['not_matched_yet']:>9}"
              f"{sum(1 for x in n if x):>9}{sum(1 for x in n if x >= 5):>5}")

    where = f"within {args.radius_mi:g} mi of" if args.radius_mi is not None else "in"
    print(f"\nSites with a street address {where} each ZIP (a site near two ZIPs counts in both; 'all' counts it once)")
    print(f"{'ZIP':<9}{'sites':>6}{'matched':>9}{'pending':>9}{'reviews':>9}{'5+':>5}")
    for z, ids in by_area.items():
        line(z, ids)
    line("all", every)
    print("\nmatched = auto + confirmed; pending = waiting for review or not looked up yet;"
          "\nreviews = at least one Google review; 5+ = five or more.")


def stale_ids(rows: dict, services: list) -> list:
    """Matches whose service id is no longer in the services database (e.g. a source was removed)."""
    live = {s["id"] for s in services}
    return sorted(k for k in rows if k not in live)


def prune(args) -> None:
    rows = read_matches()
    gone = stale_ids(rows, json.loads(SERVICES_JSON.read_text(encoding="utf-8")))
    for k in gone:
        del rows[k]
    write_matches(rows)
    print(f"Removed {len(gone)} matches for service ids no longer in services.json.")
    summary(rows, args)


def redo(args) -> None:
    """Undo answers so they are asked again: the chosen rows are dropped, `match` looks them up again
    and `review` asks them again. Nothing else changes."""
    rows = read_matches()
    svc = {s["id"]: s for s in json.loads(SERVICES_JSON.read_text(encoding="utf-8"))}
    scope = {s["id"] for s in load_services(args.zips, args.radius_mi)}
    find = (args.find or "").lower()
    mine = sorted((r for r in rows.values() if r["status"] in REVIEWED and r["service_id"] in scope
                   and (not args.by or r["reviewed_by"] == args.by)
                   and find in (svc.get(r["service_id"], {}).get("name") or "").lower()),
                  key=lambda r: (svc.get(r["service_id"], {}).get("name") or "").lower())
    if not mine:
        sys.exit("No answers found for that search.")
    for j, r in enumerate(mine, 1):
        s = svc.get(r["service_id"], {})
        ans = "YES" if r["status"] == "confirmed" else "no "
        print(f"{j:>4}) {ans}  {s.get('name')} | {s.get('address')}")
    a = input("\nNumbers to ask again (e.g. 3 17 40), or Enter for none: ").replace(",", " ").split()
    try:
        picks = {int(x) for x in a}
    except ValueError:
        sys.exit("Only numbers, please. Nothing changed.")
    if not picks <= set(range(1, len(mine) + 1)):
        sys.exit("A number is not on the list. Nothing changed.")
    for j in picks:
        del rows[mine[j - 1]["service_id"]]
    write_matches(rows)
    print(f"{len(picks)} answers undone. Now run `match` (same --zips/--radius-mi) and then `review`.")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("match", match), ("review", review), ("coverage", coverage), ("prune", prune),
                     ("redo", redo)):
        p = sub.add_parser(name)
        p.add_argument("--zips", type=lambda v: tuple(v.split(",")), default=FOCUS_ZIPS)
        p.add_argument("--radius-mi", type=float, default=None,
                       help="include sites within this many miles of each ZIP's center (default: in the ZIP only)")
        p.set_defaults(fn=fn)
        if name == "match":
            p.add_argument("--refresh", action="store_true", help="re-match rows already in the table")
        if name in ("review", "redo"):
            p.add_argument("--by", help="reviewer initials (review: recorded on each answer; redo: only theirs)")
        if name == "redo":
            p.add_argument("--find", help="only programs whose name contains this text")
    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
