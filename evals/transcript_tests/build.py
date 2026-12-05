"""Build the transcript extraction test set from its two sources.

Sources (edit these):
  fields.json     the intake fields: name, label, kind, allowed codes, hints
  cases/*.json    one synthetic transcript per case, with the expected answers
                  (a field left out of "expected" means the answer is "not stated")

Generated (never edit by hand; run `python3 build.py`):
  PROMPT.md               the extraction prompt, with the field table
  paste/<ID>.txt          prompt + transcript in one block, ready to paste into a fresh Claude chat
  expected/<ID>.md        the expected answer for every field, for checking by eye
  expected/expected.json  everything, for compare.js
  compare.html            open in any browser: copy a case, paste Claude's reply back, see the score
  CASES.md                list of cases and what each one tests

Other commands:
  python3 build.py --check              fail if a case is invalid or a generated file is out of date
  python3 build.py --rename OLD NEW     rename a field in fields.json and every case, then rebuild
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
NS = "not stated"
SPECIAL = {"not_sure", "declined"}


def load():
    fields = json.loads((HERE / "fields.json").read_text())
    cases = [json.loads(p.read_text()) for p in sorted((HERE / "cases").glob("*.json"))]
    return fields, cases


def full_expected(fields, case):
    """Every field, in form order. Missing -> not stated."""
    out = {}
    for f in fields:
        v = case["expected"].get(f["field"], NS)
        out[f["field"]] = v if isinstance(v, dict) else {"value": v}
    return out


def validate(fields, cases):
    errs = []
    spec = {f["field"]: f for f in fields}
    seen = set()
    for c in cases:
        cid = c.get("id", "?")
        if cid in seen:
            errs.append(f"{cid}: duplicate id")
        seen.add(cid)
        text = "\n".join(c["transcript"])
        date.fromisoformat(c["visit_date"])
        for name, e in c["expected"].items():
            if name not in spec:
                errs.append(f"{cid}: '{name}' is not in fields.json (renamed or removed? use --rename or delete it from the case)")
                continue
            e = e if isinstance(e, dict) else {"value": e}
            f = spec[name]
            if e.get("quote") and e["quote"] not in text:
                errs.append(f"{cid}.{name}: quote is not verbatim in the transcript: {e['quote']!r}")
            for v in [e["value"], *e.get("accept", []), *([e["optional"]] if e.get("optional") else [])]:
                bad = check_value(f, v)
                if bad:
                    errs.append(f"{cid}.{name}: {bad}")
    return errs


def check_value(f, v):
    if isinstance(v, str) and (v == NS or v in SPECIAL):
        return None
    k = f["kind"]
    codes = set(f.get("codes", {}))
    if k == "one" and codes and v not in codes:
        return f"{v!r} is not a code ({', '.join(sorted(codes))})"
    if k == "many":
        if not isinstance(v, list):
            return f"{v!r} should be a list"
        bad = [x for x in v if codes and x not in codes]
        return f"unknown codes {bad}" if bad else None
    if k == "ages" and not (v == "none" or isinstance(v, list) and all(isinstance(x, int) for x in v)):
        return f"{v!r} should be a list of whole years or 'none'"
    if k == "number" and not isinstance(v, (int, float)):
        return f"{v!r} should be a number"
    if k == "date":
        try:
            date.fromisoformat(v)
        except (TypeError, ValueError):
            return f"{v!r} should be YYYY-MM-DD"
    return None


def show(v):
    if isinstance(v, list):
        return ", ".join(str(x) for x in v) if v else "(empty)"
    return str(v)


# ---------- prompt ----------

KIND_TEXT = {"one": "one code", "many": "list of codes", "date": "YYYY-MM-DD", "number": "whole number",
             "ages": "list of ages, or \"none\"", "text": "text"}


def prompt_text(fields):
    rows = []
    for f in fields:
        if f.get("codes"):
            allowed = ", ".join(c if l.lower() == c.replace("_", " ") else f"{c} ({l})" for c, l in f["codes"].items())
            allowed += " (pick any that apply)" if f["kind"] == "many" else ""
        else:
            allowed = KIND_TEXT[f["kind"]]
        what = f["label"] + (". " + f["hint"] if f.get("hint") else "")
        rows.append(f"| {f['field']} | {what} | {allowed} |")
    example = ",\n    ".join(f'"{f["field"]}": {{"value": ..., "quote": "..."}}' for f in fields[:3])
    return f"""You are helping a benefits navigator in Washington State fill in an intake form from a prenatal or postpartum \
appointment transcript. The transcript is synthetic: made up for testing, not a real patient.

Speakers: C = clinician, P = patient (the client), I = interpreter speaking for the client, S = support person.

Rules
1. Use only what is said in the transcript. Don't fill a field from what is typical, likely, or in a chart you can't see.
2. If a field never comes up, its value is "not stated". Use "not_sure" only when the client says they don't know, and \
"declined" only when they choose not to answer. Any field may be "not stated", "not_sure" or "declined".
3. For every field you fill, give a quote: a short span copied exactly, character for character, from the transcript. \
For "not stated", the quote is "".
4. Use the allowed codes exactly as written. Lists are JSON arrays. Money is whole US dollars per month (convert weekly \
or every-two-weeks pay). Dates are YYYY-MM-DD; compute them from the visit date when the transcript gives weeks or an age.
5. A support person's words count as facts about the household. help_wanted is only what the client or support person \
asks for.
6. Reply with only the JSON below, every field included, in this order. No other text.

Fields

| field | what to put | allowed values |
|---|---|---|
{chr(10).join(rows)}

Reply format

{{
  "case_id": "<the case id given below>",
  "fields": {{
    {example},
    ...
  }}
}}
"""


def paste_text(prompt, case):
    return (prompt + f"\nCase: {case['id']}\nVisit date: {case['visit_date']}\n\nTranscript:\n<transcript>\n"
            + "\n".join(case["transcript"]) + "\n</transcript>\n")


# ---------- expected/<ID>.md ----------

def expected_md(fields, case, exp):
    lines = [f"# {case['id']}: {case['title']}", "",
             "**SYNTHETIC.** Fictional appointment written for testing. Not a real patient, clinician or recording.", "",
             f"- Visit date: {case['visit_date']}",
             f"- Setting (not given to Claude): {case['place']}",
             f"- Tests: {', '.join(case['tests'])}"]
    if case.get("reviewer_note"):
        lines.append(f"- Reviewer note: {case['reviewer_note']}")
    if case.get("origin"):
        lines.append(f"- Transcript from: {case['origin']}")
    stated = sum(1 for e in exp.values() if e["value"] != NS)
    lines += ["", f"{stated} of {len(fields)} fields have an answer; the rest should be \"not stated\".", "",
              "| Field | Expected | Also right | Evidence in transcript | Note |", "|---|---|---|---|---|"]
    for f in fields:
        e = exp[f["field"]]
        also = [show(a) for a in e.get("accept", [])]
        if e.get("optional"):
            also.append("may also include: " + ", ".join(e["optional"]))
        val = show(e["value"])
        val = val if val == NS else "**" + val + "**"
        quote = '"' + e["quote"] + '"' if e.get("quote") else ""
        lines.append(f"| {f['field']} | {val} | {'; '.join(also)} | {quote} | {e.get('note', '')} |")
    lines += ["", "## Transcript", "", "```", *case["transcript"], "```", ""]
    return "\n".join(lines)


def cases_md(fields, cases, exps):
    lines = ["# Transcript test cases", "",
             f"{len(cases)} synthetic appointment transcripts, {len(fields)} intake fields. Generated by `build.py`; "
             "edit `cases/*.json` instead.", "",
             "| Case | What it is | Tests | Setting | Fields with an answer |", "|---|---|---|---|---|"]
    for c in cases:
        n = sum(1 for e in exps[c["id"]].values() if e["value"] != NS)
        lines.append(f"| [{c['id']}](expected/{c['id']}.md) | {c['title']} | {', '.join(c['tests'])} | {c['place']} | {n} |")
    return "\n".join(lines) + "\n"


def outputs(fields, cases):
    prompt = prompt_text(fields)
    exps = {c["id"]: full_expected(fields, c) for c in cases}
    data = {"note": "SYNTHETIC test cases. Generated by build.py from fields.json and cases/*.json.",
            "fields": fields,
            "cases": [{"id": c["id"], "title": c["title"], "tests": c["tests"], "place": c["place"],
                       "visit_date": c["visit_date"], "transcript": c["transcript"], "expected": exps[c["id"]]} for c in cases]}
    files = {"PROMPT.md": "# Extraction prompt\n\nGenerated by `build.py` from `fields.json`. Paste this, then the case.\n\n"
                          "````\n" + prompt + "````\n",
             "CASES.md": cases_md(fields, cases, exps),
             "expected/expected.json": json.dumps(data, indent=1, ensure_ascii=False) + "\n"}
    for c in cases:
        files[f"paste/{c['id']}.txt"] = paste_text(prompt, c)
        files[f"expected/{c['id']}.md"] = expected_md(fields, c, exps[c["id"]])
    page = (HERE / "page.html").read_text()
    page = page.replace("/*DATA*/null", json.dumps({**data, "prompt": prompt}, ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("/*COMPARE_JS*/", (HERE / "compare.js").read_text())
    files["compare.html"] = page
    return files


def rename(old, new):
    fp = HERE / "fields.json"
    fields = json.loads(fp.read_text())
    hit = [f for f in fields if f["field"] == old]
    if not hit:
        sys.exit(f"no field {old!r} in fields.json")
    hit[0]["field"] = new
    fp.write_text(json.dumps(fields, indent=1, ensure_ascii=False) + "\n")
    for p in sorted((HERE / "cases").glob("*.json")):
        c = json.loads(p.read_text())
        if old in c["expected"]:
            c["expected"] = {(new if k == old else k): v for k, v in c["expected"].items()}
            p.write_text(json.dumps(c, indent=1, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--rename", nargs=2, metavar=("OLD", "NEW"))
    a = ap.parse_args()
    if a.rename:
        rename(*a.rename)
    fields, cases = load()
    errs = validate(fields, cases)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        sys.exit(1)
    files = outputs(fields, cases)
    if a.check:
        stale = [n for n, t in files.items() if not (HERE / n).exists() or (HERE / n).read_text() != t]
        known = set(files)
        extra = [str(p.relative_to(HERE)) for d in ("paste", "expected") for p in (HERE / d).glob("*") if str(p.relative_to(HERE)) not in known]
        if stale or extra:
            sys.exit("out of date, run python3 build.py: " + ", ".join(stale + extra))
        print(f"ok: {len(cases)} cases, {len(fields)} fields")
        return
    for d in ("paste", "expected"):
        for p in (HERE / d).glob("*"):
            if str(p.relative_to(HERE)) not in files:
                p.unlink()
    for n, t in files.items():
        p = HERE / n
        p.parent.mkdir(exist_ok=True)
        p.write_text(t)
    print(f"built {len(cases)} cases, {len(fields)} fields")


if __name__ == "__main__":
    main()
