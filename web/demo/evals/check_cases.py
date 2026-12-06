#!/usr/bin/env python3
"""Check the synthetic eval cases in cases/: shape, the 12 expected variables, speaker prefixes, zip consistency.
    python3 web/demo/evals/check_cases.py        # exits 1 on any problem"""
import json, re, sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases"
KEYS = ["Zip", "Age", "Race", "Ethnicity", "Language", "Pregnant/PP", "Gender Identity", "Insurance", "Income",
        "Social Needs", "Job Status", "Other"]
TOP = ["id", "label", "place", "synthetic", "note", "staff_role", "setting_note", "visit_date", "transcript",
       "expected", "eval_focus"]


def check(f: Path) -> list:
    c, bad = json.loads(f.read_text()), []
    if list(c) != TOP: bad.append(f"keys {list(c)}")
    if c.get("synthetic") is not True: bad.append("synthetic must be true")
    if not c["id"].startswith("SYN-") or f.stem != c["id"]: bad.append("id must start with SYN- and match the file name")
    if list(c["expected"]) != KEYS: bad.append(f"expected keys {list(c['expected'])}")
    abbr = re.search(r"\((\w+)\)$", c["staff_role"]).group(1)
    lines = [l for l in c["transcript"].split("\n") if l.strip()]
    stray = [l[:40] for l in lines if not (l.startswith(f"Staff ({abbr}): ") or l.startswith("Client: "))]
    if stray: bad.append(f"{len(stray)} lines without a speaker prefix, e.g. {stray[0]!r}")
    z = c["expected"]["Zip"]
    if z not in c["place"] or z not in c["transcript"]: bad.append(f"zip {z} not in place and transcript")
    if not 3000 <= len(c["transcript"]) <= 7000: bad.append(f"transcript length {len(c['transcript'])}")
    return bad


if __name__ == "__main__":
    files, fails = sorted(CASES.glob("SYN-*.json")), 0
    for f in files:
        bad = check(f)
        fails += bool(bad)
        print(f"{f.stem}: {'ok' if not bad else '; '.join(bad)}")
    print(f"{len(files)} cases, {fails} with problems")
    sys.exit(1 if fails or not files else 0)
