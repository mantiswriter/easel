"""Steps 3-5: confirmed intake -> program eligibility (rules engine) -> top 3 sites -> follow-up schedule.

Deterministic, no LLM, no network. Reuses:
  evals/persona_experiment/v3/engine_v3.py   18 WA programs, needs layer, follow-up dates (PR 6)
  data/services/recommend.py                 top 3 nearby sites with access burden badges (PRs 10, 11)
  data/services/out/services.json            the services database (PRs 7-12)
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "evals" / "persona_experiment" / "v3"))
sys.path.insert(0, str(ROOT / "data" / "services"))
import engine_v3 as E  # noqa: E402
import recommend as REC  # noqa: E402

SERVICES = json.loads((ROOT / "data" / "services" / "out" / "services.json").read_text())
PLACES = REC.Places(SERVICES)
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
    if p.get("employment") == "not_working" and not p.get("hours_worked_last_12mo"):
        p["hours_worked_last_12mo"] = "0"
    return p


def run(fields: dict, visit_date: str | None = None) -> dict:
    day = dt.date.fromisoformat(visit_date) if visit_date else dt.date.today()
    E.REF_DATE = day  # the engine dates everything from the visit
    p = to_row(fields)
    results = E.evaluate(p)

    programs = []
    for r in results:
        programs.append({
            "program": r["program"], "label": r["label"], "kind": r["kind"], "status": r["status"],
            "group": STATUS_GROUP.get(r["status"], "missing"), "starts": r["starts"], "note": r["note"],
            "missing": E.lst(r["missing_fields"]), "flags": E.lst(r["flags"]),
            "rules": [{"rule_id": rid, "source_id": sid, "url": E.SRC.get(sid, "")}
                      for rid, sid in zip(E.lst(r["rule_ids"]), E.lst(r["source_ids"]) + [""] * 20)],
            "sources": [{"source_id": s, "url": E.SRC.get(s, "")} for s in E.lst(r["source_ids"])],
        })

    top_steps, _ = E.plan_v3(p, results)
    asked, screened = E.needs(p)

    # recommend.py reads engine results as <PREFIX>_status / _note / _sources columns
    wide = dict(p)
    for r in results:
        k = REC.PREFIX[r["program"]]
        wide[f"{k}_status"], wide[f"{k}_starts"], wide[f"{k}_note"] = r["status"], r["starts"], r["note"]
        wide[f"{k}_sources"] = r["rule_ids"]
    sites = REC.recommend(wide, SERVICES, PLACES)

    # Follow-up schedule: engine dates + a 'did they reach the site' check per referral (same 7 days as the
    # referrals log, data/services/lib/referrals.py).
    sched = []
    for line in E.follow_ups(p, results, top_steps):
        d, what = line.split(": ", 1)
        sched.append({"date": d, "what": what, "kind": "program"})
    for s in sites["top"]:
        sched.append({"date": (day + dt.timedelta(days=7)).isoformat(),
                      "what": f"Call client: did they reach {s['name']}? Log the outcome in referrals.", "kind": "referral"})
    sched.sort(key=lambda x: (x["date"], x["kind"] != "referral"))

    return {
        "visit_date": day.isoformat(),
        "needs_asked": sorted(asked), "needs_screened": sorted(screened),
        "programs": programs,
        "top_steps": [{k: s[k] for k in ("program", "label", "status", "starts", "why", "waitlist", "link")} for s in top_steps],
        "sites": sites,
        "follow_ups": sched,
        "client_text": E.client_text(p, top_steps),
        "questions_left": [f for f in E.plan_questions(p, oracle=True)[0] if not p.get(f)],
    }
