"""Steps 3-5: confirmed intake -> program eligibility (rules engine) -> top 3 sites -> follow-up schedule.

Deterministic, no LLM, no network. Reuses:
  evals/persona_experiment/v3/engine_v3.py   18 WA programs, needs layer, follow-up dates (PR 6)
  data/services/recommend.py                 top 3 nearby sites with access burden badges (PRs 10, 11)
  data/services/out/services.json            the services database (PRs 7-12)
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "evals" / "persona_experiment" / "v3"))
sys.path.insert(0, str(ROOT / "data" / "services"))
import engine_v3 as E  # noqa: E402
import recommend as REC  # noqa: E402
sys.path.insert(0, str(HERE))
import google_places as G  # noqa: E402

SERVICES = json.loads((ROOT / "data" / "services" / "out" / "services.json").read_text())
PLACES = REC.Places(SERVICES)
BY_ID = {s["id"]: s for s in SERVICES}
# Places with a checked Google listing (auto or confirmed match): only these can show reviews.
REVIEWED = set(G.counted_place_ids())
TOP_N = 3
POOL_N = 15  # the recommender picks greedily, so its first 3 of 15 are exactly its top 3
MORE_PER_NEED = 3
UNKNOWN_WORDS = {"walk_in": "if walk-ins are OK", "no_id": "if ID is needed", "near_transit": "if it's near transit",
                 "evening_weekend": "evening or weekend hours", "no_waitlist": "if there's a waitlist",
                 "phone_option": "if you can start by phone"}


SENSITIVE_TAGS = {"substance_use_treatment", "opioid_treatment_program", "pcap", "domestic_violence", "sexual_assault",
                  "mental_health", "perinatal_mental_health", "deaf_mental_health"}
SENSITIVE_PROGRAMS = {"perinatal_support_wa"}

# Plain names for the engine's source ids (engine_v3.SRC), shown as "Based on: ..." on each program.
# Publisher + document, from each source's own URL. A test checks every engine source has one.
SOURCE_NAMES = {
    "wac-182-505-0115": "Washington rule WAC 182-505-0115",
    "hca-income-standards-2026-04": "HCA income standards, April 2026",
    "cfr-7-246-7": "Federal WIC rule, 7 CFR 246.7",
    "doh-wic-eligibility": "Department of Health: WIC eligibility",
    "wac-388-414-0001": "Washington rule WAC 388-414-0001",
    "dshs-eaz-basic-food-ce": "DSHS eligibility manual: Basic Food",
    "dshs-hr1-impact-2025": "DSHS: H.R. 1 changes, October 2025",
    "rcw-50a-15-010": "Washington law RCW 50A.15.010",
    "pfml-faq-eligibility": "Paid Leave: who is eligible",
    "hca-mss-icm-bg-2026-01": "HCA First Steps billing guide, January 2026",
    "wac-388-400-0055": "Washington rule WAC 388-400-0055",
    "wac-388-478-0035": "Washington rule WAC 388-478-0035",
    "cfr-47-54-409": "Federal Lifeline rule, 47 CFR 54.409",
    "commerce-liheap": "Commerce: LIHEAP energy help",
    "dcyf-head-start": "DCYF: Head Start",
    "changent-nfp": "Nurse-Family Partnership",
    "psw-warm-line": "Perinatal Support Washington: Warm Line",
    "commerce-diaper-program": "Commerce: WA Diaper Program",
    "wa-gov-find-food": "WA.gov: help finding food",
    "doh-family-resources": "Department of Health: family resources",
    "dcyf-wccc": "DCYF: Working Connections Child Care",
    "dcyf-wccc-copay-2026": "DCYF child care copay table, 2026",
    "wac-182-546-5300": "Washington rule WAC 182-546-5300",
    "hca-nemt": "HCA: rides to medical appointments",
    "headstart-homeless-faq": "Head Start: families without a home (FAQ)",
    "commerce-coordinated-entry": "Commerce: coordinated entry",
    "wa-gov-housing": "WA.gov: housing help",
    "doh-cyshcn": "Department of Health: children with special health care needs",
    "wac-182-532-510": "Washington rule WAC 182-532-510",
    "hca-fpo": "HCA: Family Planning Only",
    "hca-fpo-brochure-2026-04": "HCA Family Planning Only brochure, April 2026",
    "hca-fpo-noncitizen": "HCA Family Planning Only: for noncitizens",
}
SIGNUP = {"walk_in": "Walk in. No appointment needed.", "appointment": "Call to make an appointment.",
          "walk_in_or_appointment": "Walk in, or call to make an appointment.",
          "referral_only": "You need a referral first. Ask your navigator."}


def _sourced(s: dict, field: str):
    """A record value with the page it came from: the field's own evidence if it has one, else the record's source.
    None when the source doesn't say (we never fill a gap)."""
    v = s.get(field)
    if v in (None, "", [], {}):
        return None
    ev = ((s.get("evidence") or {}).get(field) or [{}])[0]
    return {"value": v, "url": ev.get("url") or s.get("source_url"), "quote": ev.get("quote")}


def _signup(s: dict) -> dict:
    """How to sign up and what to bring, only as the source states it. Unknown stays None so the message says
    'call first and ask' instead of guessing."""
    mode, idr = _sourced(s, "access_mode"), _sourced(s, "id_required")
    elig, ah = _sourced(s, "eligibility_requirements"), _sourced(s, "accepts_apple_health")
    return {
        "how": dict(mode, text=SIGNUP[mode["value"]]) if mode and mode["value"] in SIGNUP else None,
        "bring": dict(idr, text="No ID needed." if idr["value"] == "no" else "Bring a photo ID.")
        if idr and idr["value"] in ("yes", "no") else None,
        "who": dict(elig, text=str(elig["value"])) if elig else None,
        "apple_health": dict(ah, text="Takes Apple Health.") if ah and ah["value"] in (True, "yes") else None,
    }


def _locate(t: dict) -> dict:
    """Add a map point to a recommended site: exact when the source gives one, else the middle of its ZIP or city
    (marked approximate). Phone and online services with no address get none. Also adds the sourced sign-up facts
    and whether the place is sensitive to name in a text (someone else may see the phone)."""
    s = BY_ID.get(t["service_id"]) or {}
    loc, prec = PLACES.of_site(s) if s else (None, None)
    if prec not in ("exact", "zip", "city") or (prec != "exact" and not s.get("address")):
        loc, prec = None, None
    sensitive = bool(set(s.get("service_tags") or []) & SENSITIVE_TAGS or "lgbtq_affirming" in (s.get("fit_tags") or [])
                     or set(t["needs_met"]) & {"emotional_support", "safety"})
    return dict(t, lat=loc[0] if loc else None, lon=loc[1] if loc else None, map_precision=prec,
                waitlist=s.get("waitlist_status"), signup=_signup(s) if s else {}, sensitive=sensitive,
                languages=s.get("languages") or [], has_reviews=t["service_id"] in REVIEWED,
                checked=(s.get("retrieved_at") or "")[:10])


def _lower_because(t: dict, need: str, top: list) -> list:
    """Why an extra option ranks below the top 3: facts from the ranking and the record, never a guess."""
    firsts = [x for x in top if need in x["needs_met"]]
    out = []
    if not firsts:
        out.append("the top 3 went to other needs first")
    else:
        d0 = firsts[0].get("distance_km")
        if t.get("distance_km") is not None and d0 is not None and t["distance_km"] > d0:
            out.append("farther than your top pick")
        elif need not in t.get("needs_met_directly", []) and need in firsts[0].get("needs_met_directly", []):
            out.append("helps you apply, not direct help")
        else:
            out.append("a second option for this need")
    if t.get("waitlist") in ("waitlist", "closed"):
        out.append("may have a waitlist" if t["waitlist"] == "waitlist" else "says it's closed to new people")
    return out


NEARBY_KM = 40      # search and filters cover places within about 25 miles, plus phone/online ones that serve the county
NEARBY_MAX = 400


def _nearby(wide: dict, asked: set, screened: set) -> list:
    """Every place this person is eligible to use, near them or serving their county by phone/online, for the
    navigator to search and filter. Uses the recommender's own area and eligibility gates (no new rules), but not its
    ranking, so it's one fast pass over the database. Distance and need match only; the top 3 stay the recommendation."""
    res = {prog: REC.program_result(wide, prog) for prog in REC.PREFIX}
    implied = {n for n, progs in REC.NEED_PROGRAMS.items() if any(res[x]["status"] in REC.GOOD for x in progs)} - asked - screened
    home, _ = PLACES.of_person(wide.get("zip"), wide.get("county"))
    out = []
    for s in SERVICES:
        loc, prec = PLACES.of_site(s)
        km = REC.km(home, loc) if home and loc else None
        if not REC.serves_area(s, wide.get("county")):  # same area rules as the recommender
            if REC.remote(s) or s["service_area"] or km is None or km > NEARBY_KM:
                continue
        lok = (s.get("attributes") or {}).get("local_only_km")
        if lok and not (km is not None and km <= lok):
            continue
        if km is not None and km > NEARBY_KM and not REC.remote(s):
            continue
        kind, info = REC.evaluate_site(s, wide, res, asked, screened, implied)
        if kind != "candidate":
            continue
        why = (["LGBTQ+ affirming"] if "lgbtq_affirming" in s["fit_tags"] else [])
        c = {"s": s, "met": info["met"], "direct": info["direct"], "elig_label": info["elig_label"], "statuses": info["statuses"],
             "screened": screened, "km": None if REC.remote(s) and km is None else (round(km, 1) if km is not None else None),
             "km_precision": prec, "why": why, "score": 0}
        t = _locate(REC._out(c, asked))
        t["tags"] = s["service_tags"]
        t["lgbtq"] = "lgbtq_affirming" in s["fit_tags"]
        t["asked_match"] = len(set(info["met"]) & asked)
        for k in ("sector", "score", "programs", "distance_note"):  # not shown in search results
            t.pop(k, None)
        out.append(t)
    out.sort(key=lambda t: (-t["asked_match"], t["distance_km"] if t["distance_km"] is not None else 99, t["name"]))
    return out


def _more_options(extras: list, top: list, needs: list) -> list:
    """Next-ranked places for each need the person asked about, a few per need, with why each ranks lower."""
    groups = []
    for n in needs:
        items = []
        for t in extras:
            if n in t["needs_met"] and len(items) < MORE_PER_NEED:
                unknown = ([] if t.get("hours") else ["hours"]) + [UNKNOWN_WORDS[k] for k in t.get("access_unknown", []) if k in UNKNOWN_WORDS]
                items.append(dict(t, lower_because=_lower_because(t, n, top), unknown=unknown[:3]))
        if items:
            groups.append({"need": n, "items": items})
    return groups
DEFAULTS = dict(synthetic="TRUE", state="WA", religion="no_preference", lgbtq_affirming="no_preference",
                diet="none", safety="no_preference", income_confidence="estimate")
STATUS_GROUP = {"eligible_now": "now", "eligible_later": "later", "likely_fit": "now",
                "missing_info": "missing", "needs_review": "missing", "not_eligible": "no"}


def to_row(fields: dict) -> dict:
    p = dict(DEFAULTS)
    p["persona_id"] = "SYN-DEMO"
    for f, v in fields.items():
        if v not in (None, ""):
            p[f] = str(v)
    return p


def _zip_counties():
    """ZIP -> county, from the addresses of the places in our own database (no outside data)."""
    z = collections.defaultdict(collections.Counter)
    for s in SERVICES:
        if s.get("zip") and s.get("county"):
            z[str(s["zip"])[:5]][s["county"]] += 1
    return z


ZIP_COUNTIES = _zip_counties()


def county_from_zip(zip_):
    """The county for a ZIP, only when at least 90% of our places in that ZIP agree; else None (we don't guess)."""
    c = ZIP_COUNTIES.get(str(zip_ or "").strip()[:5])
    if not c:
        return None
    county, n = c.most_common(1)[0]
    return county if n / sum(c.values()) >= 0.9 else None


def priorities(p: dict, asked: set) -> list:
    """The client's ranked needs, most important first: only needs they asked for, as the navigator recorded them."""
    out = []
    for n in str(p.get("priority_needs") or "").split(";"):
        if n and n in asked and n not in out:
            out.append(n)
    return out


def _honor_priorities(top: list, extras: list, pr: list):
    """Give each of the client's top priorities (up to 3, in their order) a place in the top 3, then order the 3 by them.
    If no top-3 place covers a priority but a lower-ranked eligible place does, it replaces the pick whose loss
    costs the client least (the one whose only-here needs rank lowest for them), never one covering a higher priority. The recommender's own pool and gates are kept;
    nothing outside them is added."""
    rank = {n: i for i, n in enumerate(pr)}
    for i, need in enumerate(pr[:len(top)]):
        if not top or any(need in t["needs_met"] for t in top):
            continue
        alt = next((t for t in extras if need in t["needs_met"]), None)
        if not alt:
            continue

        def cost(j):  # best (lowest) priority rank among needs only this pick covers; 99 if none
            others = {n for k, t in enumerate(top) if k != j for n in t["needs_met"]}
            return min((rank.get(n, 50) for n in top[j]["needs_met"] if n not in others), default=99)
        j = max(range(len(top)), key=lambda j: (cost(j), j))
        if cost(j) <= i:  # every pick covers something the client ranked higher: keep them
            continue
        dropped = top[j]
        top = top[:j] + top[j + 1:] + [dict(alt, priority_swap=True)]
        extras = [dropped] + [t for t in extras if t is not alt]
    for t in top:
        best = min((rank[n] for n in t["needs_met"] if n in rank), default=None)
        t["priority_rank"] = best + 1 if best is not None else None
    top = sorted(top, key=lambda t: t["priority_rank"] or 99)  # stable: ties keep the recommender's order
    return top, extras


# specific_help code -> (broad needs it narrows, service tags that offer exactly that). Tags are the services
# database's own (data/services/lib/taxonomy); a place counts only if its record carries the tag.
SPECIFIC = {
    "prenatal_care": ({"pregnancy_and_parenting_support"}, {"prenatal_care", "midwife", "birth_center"}),
    "lactation": ({"pregnancy_and_parenting_support", "breast_pump"}, {"lactation", "breast_pump"}),
    "medical_rides": ({"transportation"}, {"nemt_broker"}),
}
SPECIFIC_BROAD = {"prenatal_care": "pregnancy_and_parenting_support", "lactation": "pregnancy_and_parenting_support",
                  "medical_rides": "transportation"}  # added to help_wanted when the model left the broad need out
SPECIFIC_POOL_N = 60  # places like a lactation clinic often rank 10th-40th in the recommender's greedy order


def _tags(t: dict) -> set:
    return set((BY_ID.get(t.get("service_id")) or {}).get("service_tags") or [])


def specific_asks(p: dict) -> list:
    return [c for c in str(p.get("specific_help") or "").split(";") if c in SPECIFIC]


def _refine(top: list, extras: list, pr: list, specific: list, asked: set = frozenset()):
    """Two swaps inside the recommender's own pool, after _honor_priorities (nothing outside the pool is added):
    1. A pick that only repeats needs other picks already cover gives its slot to a second place for the client's
       #1 priority (two food banks while the prenatal ask has one place is the wrong use of three slots).
    2. When the client named a specific kind of help (a prenatal clinic, lactation help, medical rides) and no pick
       offers it, the place that does replaces the general pick for that same need.
    Order follows the client's priorities again afterwards."""
    rank = {n: i for i, n in enumerate(pr)}
    tagset = lambda need: set().union(*[tg for c in specific for nd, tg in [SPECIFIC[c]] if need in nd]) if specific else set()

    def better(c, need):  # prefer the exact kind of help asked for, then the recommender's order
        return bool(_tags(c) & tagset(need))

    if pr and len(top) >= 2:
        first = pr[0]
        for j in range(len(top) - 1, -1, -1):
            others = {n for k, t in enumerate(top) if k != j for n in t["needs_met"]}
            if not top[j]["needs_met"] or set(top[j]["needs_met"]) - others or first in top[j]["needs_met"]:
                continue
            alts = [c for c in extras if first in c["needs_met"] and not any(_same_site(c, t) for t in top)]
            if not alts:
                break
            alt = max(alts, key=lambda c: (better(c, first), -alts.index(c)))
            extras = [top[j]] + [c for c in extras if c is not alt]
            top = top[:j] + top[j + 1:] + [dict(alt, priority_swap=True)]
            break

    for code in sorted(specific, key=lambda c: min((rank.get(n, 50) for n in SPECIFIC[c][0]), default=50)):
        needs, tags = SPECIFIC[code]
        if any(_tags(t) & tags for t in top):
            continue
        alt = next((c for c in extras if _tags(c) & tags and set(c["needs_met"]) & needs
                    and not any(_same_site(c, t) for t in top)), None)
        if not alt:
            continue
        # The general pick for the same need, whose other asked-for needs (if any) are covered by the rest or by the
        # new place. Needs the client didn't ask for (a parent group that also counts as emotional support) don't hold it.
        def replaceable(j):
            others = {n for k, t in enumerate(top) if k != j for n in t["needs_met"]} | set(alt["needs_met"])
            return set(top[j]["needs_met"]) & needs and not (set(top[j]["needs_met"]) - others) & asked
        js = [j for j in range(len(top)) if replaceable(j)]
        if not js:
            continue
        j = js[-1]
        extras = [top[j]] + [c for c in extras if c is not alt]
        top = top[:j] + [dict(alt, specific_match=code)] + top[j + 1:]

    for t in top:
        best = min((rank[n] for n in t["needs_met"] if n in rank), default=None)
        t["priority_rank"] = best + 1 if best is not None else None
    top = sorted(top, key=lambda t: t["priority_rank"] or 99)
    return top, extras


def _same_site(a: dict, b: dict) -> bool:
    return a.get("service_id") == b.get("service_id") or (a.get("name"), a.get("address")) == (b.get("name"), b.get("address"))


def _steps_by_priority(p: dict, results: list, pr: list, top_n: int = 3) -> list:
    """Top next steps in the client's order, the same ranking the places follow: for each priority, the engine's
    best-scored program for that need. Needs no program covers (pet care, say) are skipped. Slots left over
    are filled the engine's own way (plan_v3: spread across needs not yet covered)."""
    steps = E.ranked_steps(p, results)  # the engine's scores; no new rules
    top, covered = [], set()
    for need in pr:
        if len(top) >= top_n:
            break
        if need in covered:
            continue
        cands = [st for st in steps if need in st["needs"] and st not in top]
        if cands:
            best = max(cands, key=lambda st: (st["score"], -steps.index(st)))
            top.append(dict(best, for_need=need, priority_rank=pr.index(need) + 1))
            covered |= set(best["needs"])
    rest = [st for st in steps if all(st["program"] != t["program"] for t in top)]
    while rest and len(top) < top_n:
        eff = lambda st: st["score"] - (100 if st["needs"] and not set(st["needs"]) - covered else 0)
        best = max(rest, key=lambda st: (eff(st), -steps.index(st)))
        top.append(best); rest.remove(best); covered |= set(best["needs"])
    return top


ACT_STATUS = ("eligible_now", "likely_fit", "eligible_later")
STEP_KEYS = ("program", "label", "status", "starts", "why", "waitlist", "link")


def _next_steps_from_places(top: list, ranked: list, top_steps: list, pr: list, needs: set) -> list:
    """The Eligibility page's top 3 next steps, one per top 3 place and in the same order, so both pages match.
    A place that runs a program the client can apply for makes that program the step (the engine's own status and
    reason); otherwise the step is to contact the place for the need it meets. No new rules."""
    by_prog = {st["program"]: st for st in ranked}
    picked = {st["program"] for st in top_steps}
    out = []
    for i, t in enumerate(top):
        progs = [x.split(": ")[0] for x in t.get("programs", []) if x.split(": ")[-1] in ACT_STATUS]
        progs = [x for x in progs if x in by_prog and all((o["program"] or {}).get("program") != x for o in out)]
        prog = None
        if progs:  # prefer one already in the engine's top steps, then qualify-now over may-qualify, then score
            best = max(progs, key=lambda x: (x in picked, ACT_STATUS[::-1].index(by_prog[x]["status"]), by_prog[x]["score"]))
            prog = {k: by_prog[best].get(k) for k in STEP_KEYS}
        met = [n for n in t.get("needs_met_directly") or t.get("needs_met", []) if n in needs] or list(t.get("needs_met", []))
        met.sort(key=lambda n: (pr.index(n) if n in pr else 99, n))
        rank = next((pr.index(n) + 1 for n in met if n in pr), None)
        out.append({"place_index": i, "place": t["name"], "service_id": t.get("service_id"), "phone": t.get("phone") or "",
                    "needs": met, "priority_rank": rank, "program": prog})
    return out


_AGE = re.compile(r"(\d+(?:\.\d+)?)\s*(day|week|wk|month|mo|year|yr)?", re.I)


def clean_ages(v) -> str:
    """Children's ages for the engine: whole years joined by ";". People say a baby's age in days, weeks or months
    ("6 weeks", "3 months"); those are 0 years. Anything without a number is dropped, never guessed.
    "not_sure" passes through untouched."""
    if v is None or str(v).strip() in ("", "not_sure"):
        return "" if v is None else str(v).strip()
    text = re.sub(r"(\d+)\s*(?:years?|yrs?)(?:\s*old)?\s*,?\s*(?:and\s*)?\d+\s*(?:months?|mos?)", r"\1", str(v), flags=re.I)
    text = re.sub(r"\bnew\s*born\b", "0", text, flags=re.I)
    out = []
    for part in re.split(r"[;,/]|\band\b", text):
        m = _AGE.search(part)
        if not m:
            continue
        n, unit = float(m.group(1)), (m.group(2) or "year").lower()
        out.append(str(int(n // 12) if unit.startswith("mo") else 0 if unit[0] in "dw" else int(n)))
    return ";".join(out)


def run(fields: dict, visit_date: str | None = None) -> dict:
    day = dt.date.fromisoformat(visit_date) if visit_date else dt.date.today()
    E.REF_DATE = day  # the engine dates everything from the visit
    p = to_row(fields)
    if "children_ages" in p:
        p["children_ages"] = clean_ages(p["children_ages"])
    specific = specific_asks(p)
    # A specific ask is also its broad need: a prenatal clinic request is support during pregnancy.
    hw = [x for x in str(p.get("help_wanted") or "").split(";") if x]
    for code in specific:
        if not set(hw) & SPECIFIC[code][0]:
            hw.append(SPECIFIC_BROAD[code])
    if hw:
        p["help_wanted"] = ";".join(hw)
    # People say their ZIP far more often than their county. Without a county, the area check lets through places
    # with no county of their own (e.g. a Chelan-only bus service for a Federal Way client), so fill it from the ZIP.
    # The database names counties bare ("Whatcom"); a draft that says "Whatcom County" would fail every area check.
    if p.get("county"):
        p["county"] = re.sub(r"\s+county\s*$", "", p["county"].strip(), flags=re.I)
    county_filled = None
    if not p.get("county") and p.get("zip"):
        county_filled = county_from_zip(p["zip"])
        if county_filled:
            p["county"] = county_filled
    results = E.evaluate(p)

    programs = []
    for r in results:
        programs.append({
            "program": r["program"], "label": r["label"], "kind": r["kind"], "status": r["status"],
            "group": STATUS_GROUP.get(r["status"], "missing"), "starts": r["starts"], "note": r["note"],
            "missing": E.lst(r["missing_fields"]), "flags": E.lst(r["flags"]),
            "rules": [{"rule_id": rid, "source_id": sid, "url": E.SRC.get(sid, "")}
                      for rid, sid in zip(E.lst(r["rule_ids"]), E.lst(r["source_ids"]) + [""] * 20)],
            "sources": [{"source_id": s, "url": E.SRC.get(s, ""), "name": SOURCE_NAMES.get(s, s)}
                        for s in dict.fromkeys(E.lst(r["source_ids"]))],
        })

    top_steps, _ = E.plan_v3(p, results)
    asked, screened = E.needs(p)

    # recommend.py reads engine results as <PREFIX>_status / _note / _sources columns
    wide = dict(p)
    for r in results:
        k = REC.PREFIX[r["program"]]
        wide[f"{k}_status"], wide[f"{k}_starts"], wide[f"{k}_note"] = r["status"], r["starts"], r["note"]
        wide[f"{k}_sources"] = r["rule_ids"]
    sites = REC.recommend(wide, SERVICES, PLACES, top_n=SPECIFIC_POOL_N if specific else POOL_N)
    pool = [_locate(t) for t in sites["top"]]
    sites["top"], extras = pool[:TOP_N], pool[TOP_N:]
    pr = priorities(p, asked)
    if pr:
        sites["top"], extras = _honor_priorities(sites["top"], extras, pr)
        top_steps = _steps_by_priority(p, results, pr)
    if pr or specific:
        sites["top"], extras = _refine(sites["top"], extras, pr, specific, set(asked))
    sites["priorities"] = pr
    next_steps = _next_steps_from_places(sites["top"], E.ranked_steps(p, results), top_steps, pr, asked | screened)
    rank = {n: i for i, n in enumerate(pr)}
    order = lambda n: (rank.get(n, 99), n)  # the client's order first, then the rest alphabetically
    sites["unmet_needs"] = sorted(set(asked | screened) - {n for t in sites["top"] for n in t["needs_met"]}, key=order)
    sites["more"] = _more_options(extras, sites["top"], sorted(asked, key=order) + sorted(screened))
    nearby = _nearby(wide, set(asked), set(screened))
    sites["county_from_zip"] = bool(county_filled)
    sites["nearby"], sites["nearby_total"] = nearby[:NEARBY_MAX], len(nearby)  # capped: best need match, then nearest
    home, home_prec = PLACES.of_person(p.get("zip"), p.get("county"))
    # The client's area, never an address: the middle of the places we know in their ZIP (or county).
    sites["home"] = {"lat": home[0], "lon": home[1], "precision": home_prec} if home else None

    # Follow-up schedule: engine dates + a 'did they reach the site' check per referral (same 7 days as the
    # referrals log, data/services/lib/referrals.py).
    # The engine's "Ask about X" lines only collect more data, so they leave the schedule and become the
    # ranked follow-up questions below. Each referral check carries the escalation: if the client hasn't
    # reached the place, the navigator offers to call it for them.
    sched = []
    for line in E.follow_ups(p, results, top_steps):
        d, what = line.split(": ", 1)
        if not what.startswith("Ask about "):
            sched.append({"date": d, "what": what, "kind": "program"})
    for s in sites["top"]:
        sched.append({"date": (day + dt.timedelta(days=7)).isoformat(),
                      "what": f"Call client: did they reach {s['name']}? Log the outcome in referrals.", "kind": "referral",
                      "site": s["name"], "phone": s.get("phone") or "", "service_id": s.get("service_id")})
    sched.sort(key=lambda x: (x["date"], x["kind"] != "referral"))

    return {
        "visit_date": day.isoformat(),
        "needs_asked": sorted(asked), "needs_screened": sorted(screened),
        "programs": programs,
        "top_steps": [dict({k: s[k] for k in ("program", "label", "status", "starts", "why", "waitlist", "link")},
                           for_need=s.get("for_need"), priority_rank=s.get("priority_rank"),
                           client_link=E.CLIENT_LINK.get(s["program"]), sensitive=s["program"] in SENSITIVE_PROGRAMS)
                      for s in top_steps],
        "sites": sites,
        "next_steps": next_steps,
        "follow_ups": sched,
        "client_text": E.client_text(p, top_steps),
        "questions_left": [f for f in E.plan_questions(p, oracle=True)[0] if not p.get(f)],
        "follow_up_questions": follow_up_questions(p, results),
    }


# Engine missing-field names -> intake fields (the UI shows the survey's own question for each).
_MISSING_TO_FIELDS = {"income": ["household_income_monthly"],
                      "household (adults / children_ages)": ["adults_in_household", "children_ages"]}


def follow_up_questions(p: dict, results: list) -> list:
    """Questions that could still change a result, most programs affected first. The UI shows the top 3."""
    progs = {}
    for r in results:
        for m in E.lst(r["missing_fields"]):
            progs.setdefault(m, set()).add(E.SHORT_LABEL.get(r["program"], r["program"]))
    out = []
    for m, names in progs.items():
        fields = [f for f in _MISSING_TO_FIELDS.get(m, [m]) if not p.get(f)] or _MISSING_TO_FIELDS.get(m, [m])
        out.append({"fields": fields, "plain": E.FIELD_PLAIN.get(m, ""), "programs": sorted(names)})
    out.sort(key=lambda q: (-len(q["programs"]), q["fields"][0]))
    return out
