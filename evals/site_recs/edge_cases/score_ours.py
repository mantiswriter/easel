#!/usr/bin/env python3
"""Score our top 3 on the 100 edge-case profiles with the benchmark rubric (evals/benchmark_unite_us/score.py).

    python3 evals/site_recs/edge_cases/score_ours.py      (run run.py first; it writes recs.json and intake.csv)

Same 7 dimensions, each 0-2. A, L, C, X and S are computed exactly as in the benchmark. N (need match) and E
(eligibility) were rater judgments in the benchmark; here they are RULE-BASED PROXIES, because no rater has read
these 300 picks:
  N  2 = meets a need the person asked for directly (gives the help itself); 1 = meets an asked need only through
     a hotline or navigator, or meets a need their screening answers raised; 0 = meets neither.
  E  2 = engine says eligible now / likely fit, or the site is open to anyone; 1 = eligible later, needs review or
     missing info; 0 = not eligible.
Proxies are generous where a rater would be strict (a pick can match the need tag and still be a poor fit), so
read N and E as an upper bound. No Unite Us data is used: its terms forbid collecting its listings.
Writes scores.csv and SCORES.md. Deterministic, no network.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from personas_src import P  # noqa: E402

TRAVEL_KM = {"none": 5, "public_transit": 15, "rideshare": 20, "car": 40}
LANG_MATCH = {"Chinese": ("mandarin", "chinese", "cantonese"), "Russian": ("russian",),
              "Sign language": ("asl", "sign"), "ASL": ("asl", "sign")}
GOOD_E = {"eligible_now", "likely_fit", "open to anyone"}
MID_E = {"eligible_later", "needs_review", "missing_info"}
RURAL = {"Adams", "Asotin", "Columbia", "Ferry", "Garfield", "Jefferson", "Klickitat", "Lincoln", "Okanogan",
         "Pacific", "Pend Oreille", "San Juan", "Skamania", "Stevens", "Wahkiakum", "Whitman", "Douglas", "Lewis",
         "Mason", "Grays Harbor", "Kittitas", "Clallam", "Grant", "Chelan", "Walla Walla", "Island", "Cowlitz",
         "Franklin"}


def score_pick(t, s, p, rec):
    asked, screened = set(rec["needs_asked"]), set(rec["needs_screened"])
    met, direct = set(t["needs_met"]), set(t["needs_met_directly"])
    n = 2 if direct & asked else 1 if met & (asked | screened) else 0
    e = 2 if t["eligibility"] in GOOD_E else 1 if t["eligibility"] in MID_E else 0
    limit = TRAVEL_KM.get(p.get("transport") or "", 15)
    remote = t["distance_km"] is None and bool(t["phone"]) and not t["address"]
    if remote or set(t["modality"] or []) <= {"phone", "virtual", "online"} and t["modality"]:
        a = 2
    elif t["distance_km"] is None:
        a = 1
    else:
        d = t["distance_km"]
        a = 2 if d <= limit else 1 if d <= 2 * limit else 0
    lang = p.get("language") or "English"
    langs = " ".join(s.get("languages") or []).lower()
    if lang == "English":
        l = 2
    else:
        want = LANG_MATCH.get(lang, (lang.lower(),))
        l = 2 if any(w in langs for w in want) else 1 if not langs else 0
    pts = bool(t["phone"]) + bool(t["hours"]) + bool(t["address"] or remote)
    c = 2 if pts == 3 else 1 if pts == 2 else 0
    x = 2 if t["eligibility"] in ("eligible_now", "eligible_later", "likely_fit") and t["programs"] else \
        1 if (s.get("eligibility_notes") or s.get("eligibility_requirements") or t["eligibility"]) else 0
    sc = 2 if t["source_url"] else 1
    return dict(N=n, E=e, A=a, L=l, C=c, X=x, S=sc)


def main():
    recs = {r["persona_id"]: r for r in json.loads((HERE / "recs.json").read_text())}
    rows_in = {r["persona_id"]: r for r in csv.DictReader((HERE / "intake.csv").open())}
    services = {s["id"]: s for s in json.loads((ROOT / "data" / "services" / "out" / "services.json").read_text())}
    out, per = [], []
    for c in P:
        pid = "SYN-" + c["id"]
        rec, p = recs[pid], rows_in[pid]
        slots = []
        for i, t in enumerate(rec["top"][:3], 1):
            d = score_pick(t, services[t["service_id"]], p, rec)
            d.update(core=d["N"] + d["E"] + d["A"] + d["L"] + d["C"])
            d.update(total=d["core"] + d["X"] + d["S"], profile=c["id"], county=p["county"], rank=i, name=t["name"])
            out.append(d)
            slots.append(d)
        asked = set(rec["needs_asked"])
        got = {n for t in rec["top"] for n in t["needs_met"]}
        gotd = {n for t in rec["top"] for n in t["needs_met_directly"]}
        per.append(dict(profile=c["id"], county=p["county"], language=p.get("language") or "English",
                        urgent=bool({"safety"} & (asked | set(rec["needs_screened"]))
                                    or ("housing" in asked | set(rec["needs_screened"])
                                        and p.get("housing_status") in ("doubled_up", "shelter", "no_steady_place",
                                                                         "hotel_motel", "at_risk"))),
                        core=sum(s["core"] for s in slots) / 3, n_asked=len(asked),
                        covered=len(asked & got), direct=len(asked & gotd),
                        full=bool(asked) and asked <= got, inelig=sum(s["E"] == 0 for s in slots), slots=len(slots)))
    with (HERE / "scores.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["profile", "county", "rank", "name", "N", "E", "A", "L", "C", "X", "S",
                                          "core", "total"])
        w.writeheader()
        w.writerows({k: r[k] for k in w.fieldnames} for r in out)

    def summary(group):
        if not group:
            return None
        asked = sum(g["n_asked"] for g in group)
        with_asks = [g for g in group if g["n_asked"]]
        slots = sum(g["slots"] for g in group)
        return dict(n=len(group), core=round(mean(g["core"] for g in group), 2),
                    covered=round(100 * sum(g["covered"] for g in group) / asked) if asked else None,
                    direct=round(100 * sum(g["direct"] for g in group) / asked) if asked else None,
                    full=f"{sum(g['full'] for g in with_asks)}/{len(with_asks)}",
                    inelig=round(100 * sum(g["inelig"] for g in group) / slots, 1) if slots else None)

    groups = [("All 100 profiles", per),
              ("King County", [g for g in per if g["county"] == "King"]),
              ("Rest of the state", [g for g in per if g["county"] != "King"]),
              ("Rural counties", [g for g in per if g["county"] in RURAL]),
              ("Urban counties", [g for g in per if g["county"] not in RURAL]),
              ("English", [g for g in per if g["language"] == "English"]),
              ("Other languages", [g for g in per if g["language"] != "English"]),
              ("Urgent need (safety, or housing when at risk)", [g for g in per if g["urgent"]])]
    dims = {k: round(mean(r[k] for r in out), 2) for k in ("N", "E", "A", "L", "C", "X", "S")}
    md = ["# Our top 3 on the 100 edge-case profiles, benchmark rubric", "",
          "Generated by `score_ours.py`. Same rubric as `evals/benchmark_unite_us/score.py`; **N (need) and E "
          "(eligibility) are rule-based proxies here, not rater judgments**, so treat them as an upper bound. "
          "No Unite Us comparison: its terms of service forbid collecting its listings without written consent.", "",
          "| Group | Profiles | Core fit per slot (of 10) | Asked needs covered | Met directly | Fully covered | "
          "Clearly ineligible picks |", "|---|---|---|---|---|---|---|"]
    for name, g in groups:
        s = summary(g)
        if s:
            md.append(f"| {name} | {s['n']} | {s['core']} | {s['covered']}% | {s['direct']}% | {s['full']} | "
                      f"{s['inelig']}% |")
    md += ["", "Mean per dimension (0-2): " + ", ".join(f"{k} {v}" for k, v in dims.items()), "",
           "For reference, on the 26 benchmark cases (rater-judged): core fit 8.22, asked needs covered 98%, "
           "fully covered 25 of 26.", "",
           "## Lowest-scoring profiles", "", "| Profile | County | Language | Core fit | Asked covered |", "|---|---|---|---|---|"]
    for g in sorted(per, key=lambda g: g["core"])[:10]:
        md.append(f"| {g['profile']} | {g['county']} | {g['language']} | {g['core']:.2f} | {g['covered']}/{g['n_asked']} |")
    (HERE / "SCORES.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[6:6 + len(groups)]))
    print(dims)


if __name__ == "__main__":
    main()
