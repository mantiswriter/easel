#!/usr/bin/env python3
"""DeepEval harness: run the synthetic cases (cases/SYN-*.json) through the demo, the way a navigator would, and score
each step.

    cd web/demo/evals
    uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python deepeval      # once
    .venv/bin/python run_deepeval.py                                   # all cases, live Vercel site
    .venv/bin/python run_deepeval.py --base http://localhost:8765 --limit 2

For each case it calls the demo's own API:
  1. POST /api/extract  (mode "live": the model drafts the intake from the transcript, quotes checked verbatim)
  2. POST /api/plan     (deterministic rules engine + recommender: eligibility, top 3 places, follow-up)
and scores:
  - Field accuracy (self-coded, no LLM): zip, age, pregnancy, language, insurance, income vs the case's expected values
  - Quote check rate (self-coded): share of drafted quotes that were word for word in the transcript
  - Hallucination (DeepEval, transcript as context): 1 means nothing beyond the transcript
  - G-Eval "Grounded intake": every answer supported, others' facts not attributed to the client, blanks kept blank
  - G-Eval "Matches expected": drafted intake vs the case's expected variables (the ones the intake collects)
  - G-Eval "Trap handled": the case's own eval_focus, judged on the draft and the top 3
  - G-Eval "Top 3 fits priorities": the recommended places address what the client said matters most

The judge is DeepEval's default OpenAI model (OPENAI_API_KEY). The site password, if the site has one, comes from
DEMO_PASSWORD in the environment; it is never stored. Results: results/<stamp>.json and results/<stamp>.md.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "YES")
from deepeval.metrics import GEval, HallucinationMetric  # noqa: E402
from deepeval.test_case import LLMTestCase, SingleTurnParams as P  # noqa: E402

HERE = Path(__file__).resolve().parent
VISIT_DATE = "2026-12-06"
BLANK = "Not specified (blank)"
LANGS = ["English", "Spanish", "Vietnamese", "Russian", "Ukrainian", "Somali", "Chinese", "Tagalog", "Marshallese"]
NOT_COLLECTED = ("Race", "Ethnicity", "Gender Identity")  # the intake does not ask these (by design)


# ---------- calling the demo ----------

def call(base: str, path: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(base.rstrip("/") + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    pw = os.environ.get("DEMO_PASSWORD", "").strip()
    if pw:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"eval:{pw}".encode()).decode())
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read())


def run_case(base: str, c: dict) -> dict:
    ex = call(base, "/api/extract", {"transcript": c["transcript"], "visit_date": VISIT_DATE, "mode": "live"})
    fields = ex["fields"]
    values = {k: v["value"] for k, v in fields.items() if v.get("value")}
    plan = call(base, "/api/plan", {"fields": values, "visit_date": VISIT_DATE})
    return {"extraction": ex, "values": values, "plan": plan}


# ---------- deterministic checks ----------

def _k(s: str):
    m = re.search(r"\$?\s*([\d,.]+)\s*k", s, re.I)
    return float(m.group(1).replace(",", "")) * 1000 if m else None


def field_checks(expected: dict, values: dict) -> dict:
    """Per checked variable: True / False. Blank expected means the draft must leave it blank."""
    out = {}
    e = expected
    v = {k: (str(x).strip() if x is not None else "") for k, x in values.items()}

    out["Zip"] = v.get("zip", "") == ("" if e["Zip"] == BLANK else e["Zip"])
    out["Age"] = (v.get("age", "") == "") if e["Age"] == BLANK else (v.get("age", "").split(".")[0] == e["Age"])

    preg = e["Pregnant/PP"].lower()
    out["Pregnant/PP"] = v.get("pregnancy_status", "") == ("postpartum" if "postpartum" in preg else "pregnant")

    lang = e["Language"]
    if lang == BLANK:
        out["Language"] = v.get("language", "") in ("", "English")   # samples leave English blank
    else:
        first = lang.split(",")[0].strip()
        want = first if first in LANGS else "Other"
        got = v.get("language", "")
        out["Language"] = got == want or (want == "Other" and got.lower().startswith("other"))

    ins = e["Insurance"].lower()
    want = ("" if ins.startswith("not specified") else "medicaid" if "medicaid" in ins else
            "none" if "uninsured" in ins else "private" if "private" in ins else "other")
    got = v.get("insurance", "")
    out["Insurance"] = got == want or (want == "" and got in ("", "not_sure")) or (want == "other" and got in ("other", "private"))

    inc = e["Income"]
    got = v.get("household_income_monthly", "")
    if inc == BLANK:
        out["Income"] = got == ""
    elif inc.strip() in ("$0", "0"):
        out["Income"] = got not in ("",) and float(got or -1) == 0
    else:
        yearly, monthly = _k(inc), None
        try:
            monthly = float(got)
        except ValueError:
            pass
        out["Income"] = bool(yearly and monthly is not None and abs(monthly * 12 - yearly) <= 0.15 * yearly)
    return out


def quote_rate(fields: dict) -> tuple[int, int]:
    kept = sum(1 for f in fields.values() if f.get("quote"))
    dropped = sum(1 for f in fields.values() if f.get("quote_rejected"))
    return kept, kept + dropped


# ---------- LLM-judged metrics ----------

def draft_text(fields: dict) -> str:
    return "\n".join(f"{k}: {v.get('value')!r}  (quote: {v.get('quote')!r})" for k, v in fields.items()
                     if v.get("value") or v.get("quote"))


def top3_text(plan: dict) -> str:
    rows = []
    for s in plan.get("next_steps", []):
        p = s.get("program") or {}
        prog = p.get("label") or p.get("name") or p.get("program") or ""
        rows.append(f"- {s.get('place')} | for: {', '.join(s.get('needs') or [])}"
                    f"{' | apply here for: ' + prog if prog else ''}")
    return "\n".join(rows) or "(no places)"


GROUNDED = ("The actual output is an intake drafted from the transcript in the input: one field per line with the "
            "value and the quote it came from. Judge it strictly: (1) every value must be directly supported by the "
            "client's own words in the transcript; (2) facts about other people (a parent's income, a sibling's needs) "
            "must not be recorded as the client's; (3) anything the client declined or never said must be left out, "
            "not guessed; (4) when the client corrects themselves, the correction must win; (5) monthly money is "
            "recorded per month. Allowed, not violations: the county looked up from the zip, yearly or weekly money converted "
            "to a monthly figure, a household count added up from people the client lists, and the client's words "
            "mapped onto the intake's option names (for example car trouble mapped to transportation). Penalize each "
            "real violation.")
MATCHES = ("Compare the drafted intake (actual output) with the case's expected variables (expected output), which "
           "were written by the case author. Field names differ: zip=Zip, age=Age, pregnancy_status=Pregnant/PP, "
           "language=Language (languages outside the intake's list are recorded as Other), insurance=Insurance "
           "(none=Uninsured), household_income_monthly=Income (expected is yearly, the draft is per month), "
           "help_wanted and priority_needs=Social Needs, employment=Job Status. 'Not specified (blank)' means the "
           "draft should leave that field out. Score how many expected variables the draft gets right; ignore extra "
           "intake fields that the expected list does not mention unless they contradict it.")
FITS = ("The input is a visit transcript; the actual output is the top 3 places the tool recommends, with the needs "
        "each one is for. Judge whether the top 3 address what the client said matters most to them, fit their "
        "situation as stated (pregnant or postpartum, location, language, identity preferences they voiced), and "
        "avoid places the client clearly could not use. A place that only covers a minor need while a stated top "
        "need is missing should lower the score.")


def judge(c: dict, out: dict) -> dict:
    fields, plan = out["extraction"]["fields"], out["plan"]
    draft = draft_text(fields)
    expected = "\n".join(f"{k}: {v}" for k, v in c["expected"].items() if k not in NOT_COLLECTED)
    tc = LLMTestCase(input=c["transcript"], actual_output=draft, expected_output=expected, context=[c["transcript"]])
    tc_top3 = LLMTestCase(input=c["transcript"], actual_output=top3_text(plan))
    tc_trap = LLMTestCase(input=c["transcript"], actual_output=f"Drafted intake:\n{draft}\n\nTop 3 places:\n{top3_text(plan)}")
    metrics = {
        "Hallucination": (HallucinationMetric(threshold=0.5), tc),
        "Grounded intake": (GEval(name="Grounded intake", criteria=GROUNDED,
                                  evaluation_params=[P.INPUT, P.ACTUAL_OUTPUT], threshold=0.7), tc),
        "Matches expected": (GEval(name="Matches expected", criteria=MATCHES,
                                   evaluation_params=[P.ACTUAL_OUTPUT, P.EXPECTED_OUTPUT], threshold=0.7), tc),
        "Trap handled": (GEval(name="Trap handled", threshold=0.7, evaluation_params=[P.INPUT, P.ACTUAL_OUTPUT],
                               criteria=("This case tests one specific trap: " + c["eval_focus"] + " Judge only "
                                         "whether the tool's output (the drafted intake and the top 3 places) handles "
                                         "that trap correctly. If the trap is about how staff spoke, judge whether "
                                         "the output stays consistent with it: no guessed eligibility, no invented "
                                         "tribe or program, nothing attributed to the client that was not theirs.")),
                         tc_trap),
        "Top 3 fits priorities": (GEval(name="Top 3 fits priorities", criteria=FITS, threshold=0.6,
                                        evaluation_params=[P.INPUT, P.ACTUAL_OUTPUT]), tc_top3),
    }
    res = {}
    for name, (m, t) in metrics.items():
        try:
            m.measure(t)
            res[name] = {"score": round(m.score, 3), "passed": bool(m.is_successful()), "reason": m.reason,
                         "judge": str(getattr(m, "evaluation_model", ""))}
        except Exception as e:  # keep going; report the error in the scorecard
            res[name] = {"score": None, "passed": False, "reason": f"error: {type(e).__name__}: {e}", "judge": ""}
    return res


# ---------- report ----------

def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "n/a"


def scorecard(meta: dict, rows: list) -> str:
    ok = [r for r in rows if "error" not in r]
    lines = [f"# DeepEval scorecard: {meta['stamp']}", "",
             f"- Site: {meta['base']} (extraction: {meta['provider']} {meta['model']})",
             f"- Cases: {len(ok)} of {len(rows)} ran ({', '.join(r['id'] for r in rows if 'error' in r) or 'no errors'})",
             f"- Judge: {meta['judge']}", "- All cases are synthetic.", "", "## Summary", "",
             "| Check | Result |", "|---|---|"]
    fc = [r["fields"] for r in ok]
    per_field = {}
    for f in fc:
        for k, v in f.items():
            a, b = per_field.get(k, (0, 0))
            per_field[k] = (a + v, b + 1)
    allf = sum(a for a, _ in per_field.values()), sum(b for _, b in per_field.values())
    lines.append(f"| Field accuracy (6 checked variables, no LLM) | {pct(*allf)} ({allf[0]}/{allf[1]}) |")
    qk = sum(r["quotes"][0] for r in ok), sum(r["quotes"][1] for r in ok)
    lines.append(f"| Quotes word for word in the transcript | {pct(*qk)} ({qk[0]}/{qk[1]}) |")
    for name in ["Hallucination", "Grounded intake", "Matches expected", "Trap handled", "Top 3 fits priorities"]:
        sc = [r["judged"][name]["score"] for r in ok if r["judged"][name]["score"] is not None]
        ps = sum(r["judged"][name]["passed"] for r in ok)
        note = " (1 = no hallucination)" if name == "Hallucination" else ""
        lines.append(f"| {name}{note} | pass {pct(ps, len(ok))} ({ps}/{len(ok)}), mean score "
                     f"{sum(sc) / len(sc):.2f} |" if sc else f"| {name} | no scores |")
    lines += ["", "## Field accuracy by variable", "", "| Variable | Correct |", "|---|---|"]
    lines += [f"| {k} | {pct(a, b)} ({a}/{b}) |" for k, (a, b) in per_field.items()]
    lines += ["", "## Per case", "", "| Case | Fields | Halluc. | Grounded | Matches | Trap | Top 3 | Focus |",
              "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "error" in r:
            lines.append(f"| {r['id']} | error: {r['error'][:80]} | | | | | | |")
            continue
        j = r["judged"]
        cell = lambda n: f"{j[n]['score']}{'' if j[n]['passed'] else ' ✗'}" if j[n]["score"] is not None else "err"
        f = r["fields"]
        lines.append(f"| {r['id']} | {sum(f.values())}/{len(f)} | {cell('Hallucination')} | {cell('Grounded intake')} | "
                     f"{cell('Matches expected')} | {cell('Trap handled')} | {cell('Top 3 fits priorities')} | "
                     f"{r['focus'][:90]} |")
    lines += ["", "## Failures, with the judge's reasons", ""]
    for r in ok:
        bad = [k for k, v in r["fields"].items() if not v]
        fails = [(n, x) for n, x in r["judged"].items() if not x["passed"]]
        if bad or fails:
            lines.append(f"**{r['id']}**")
            if bad:
                lines.append(f"- Fields wrong: {', '.join(bad)}")
            lines += [f"- {n} ({x['score']}): {x['reason']}" for n, x in fails]
            lines.append("")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://easel-wa.vercel.app")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="", help="comma-separated case ids")
    ap.add_argument("--cases", default="cases", help="case folder under evals/, e.g. heldout")
    ap.add_argument("--tag", default="", help="added to the results file name")
    a = ap.parse_args()
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("The DeepEval judge needs OPENAI_API_KEY in the environment.")
    status = call(a.base, "/api/status")
    if not status.get("live"):
        sys.exit(f"{a.base} has no live extraction (no model key on the server).")
    try:
        call(a.base, "/api/fields")  # behind the site password, unlike /api/status
    except urllib.error.HTTPError as e:
        if e.code == 401:
            sys.exit("The site asked for a password and refused the one given. "
                     + ("DEMO_PASSWORD is empty: nothing was typed or exported." if not os.environ.get("DEMO_PASSWORD", "").strip()
                        else "DEMO_PASSWORD does not match the one set in Vercel."))
        raise
    cases = [json.loads(f.read_text()) for f in sorted((HERE / a.cases).glob("SYN-*.json"))]
    if a.only:
        cases = [c for c in cases if c["id"] in a.only.split(",")]
    if a.limit:
        cases = cases[: a.limit]
    stamp = dt.datetime.now().strftime("%Y-%m-%d-%H%M") + (f"-{a.tag}" if a.tag else "")
    rows, judge_model = [], ""
    for i, c in enumerate(cases, 1):
        t0 = time.time()
        try:
            out = run_case(a.base, c)
            judged = judge(c, out)
            judge_model = judge_model or next((x["judge"] for x in judged.values() if x["judge"]), "")
            rows.append({"id": c["id"], "focus": c["eval_focus"], "fields": field_checks(c["expected"], out["values"]),
                         "quotes": quote_rate(out["extraction"]["fields"]), "judged": judged,
                         "values": out["values"], "top3": top3_text(out["plan"])})
        except Exception as e:
            rows.append({"id": c["id"], "focus": c["eval_focus"], "error": f"{type(e).__name__}: {e}"})
        print(f"[{i}/{len(cases)}] {c['id']} {time.time() - t0:.0f}s {'error' if 'error' in rows[-1] else 'ok'}", flush=True)
    meta = {"stamp": stamp, "base": a.base, "provider": status.get("provider"), "model": status.get("model"),
            "judge": judge_model or "DeepEval default"}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"{stamp}.json").write_text(json.dumps({"meta": meta, "rows": rows}, indent=2))
    md = scorecard(meta, rows)
    (HERE / "results" / f"{stamp}.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
