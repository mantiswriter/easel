#!/usr/bin/env python3
"""Run LIVE Claude extraction on the bundled synthetic visits and compare with the saved extractions.

    pip install anthropic && ant auth login      # or export ANTHROPIC_API_KEY=...
    python3 web/demo/live_check.py               # all 27 visits (about 27 API calls)
    python3 web/demo/live_check.py --ids DEMO-01,AMB-01

For each visit: how many fields Claude filled, how many quotes passed the verbatim check, how many values match
the saved (hand-checked) extraction, and whether the rules engine and top 3 come out the same. Writes
web/demo/live_check_results.json and prints a summary. Synthetic transcripts only.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract as X  # noqa: E402
import pipeline as P  # noqa: E402

LISTS = {"help_wanted", "current_benefits", "risk_factors", "children_ages", "safety"}


def norm(f, v):
    v = (v or "").strip()
    if f in LISTS:
        return ";".join(sorted(x.strip() for x in v.split(";") if x.strip()))
    return v.upper() if f == "first_pregnancy" else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", help="comma-separated sample ids (default: all)")
    ap.add_argument("--out", default=str(HERE / "live_check_results.json"))
    a = ap.parse_args()
    want = set(a.ids.split(",")) if a.ids else None
    rows = []
    for s in X.SAMPLES:
        if want and s["id"] not in want:
            continue
        t0 = time.time()
        try:
            live = X.extract(s["transcript"], s["visit_date"], mode="live")
        except Exception as e:  # report and keep going
            print(f"{s['id']}: ERROR {type(e).__name__}: {e}")
            rows.append({"id": s["id"], "error": f"{type(e).__name__}: {e}"})
            continue
        secs = round(time.time() - t0, 1)
        saved = X.verify(s["transcript"], s["fields"])
        lf, sf = live["fields"], saved
        filled = {f for f, v in lf.items() if v["value"]}
        quoted = [f for f, v in lf.items() if v["quote"]]
        rejected = {f: v["quote_rejected"] for f, v in lf.items() if v["quote_rejected"]}
        keys = set(sf) | filled
        diffs = {f: {"saved": sf.get(f, {}).get("value", ""), "live": lf.get(f, {}).get("value", "")}
                 for f in sorted(keys) if norm(f, sf.get(f, {}).get("value")) != norm(f, lf.get(f, {}).get("value"))}
        r_live = P.run({f: v["value"] for f, v in lf.items()}, s["visit_date"])
        r_saved = P.run({f: v["value"] for f, v in sf.items()}, s["visit_date"])
        st_l = {p["program"]: p["status"] for p in r_live["programs"]}
        st_s = {p["program"]: p["status"] for p in r_saved["programs"]}
        prog_diff = {k: {"saved": st_s[k], "live": st_l[k]} for k in st_s if st_s[k] != st_l[k]}
        top_l = [t["program"] for t in r_live["top_steps"]]
        top_s = [t["program"] for t in r_saved["top_steps"]]
        row = {"id": s["id"], "seconds": secs, "fields_filled": len(filled), "quotes": len(quoted),
               "quotes_rejected": rejected, "value_diffs": diffs, "fields_compared": len(keys),
               "fields_matching": len(keys) - len(diffs), "program_status_diffs": prog_diff,
               "top3_same": top_l == top_s, "top3_live": top_l, "top3_saved": top_s}
        rows.append(row)
        print(f"{s['id']}: {secs}s, {len(filled)} fields, quotes {len(quoted)} ok / {len(rejected)} dropped, "
              f"values {row['fields_matching']}/{len(keys)} match saved, {len(prog_diff)} program status diffs, "
              f"top 3 {'same' if row['top3_same'] else 'DIFFERENT'}")
    ok = [r for r in rows if "error" not in r]
    summary = {
        "model": X.MODEL, "visits": len(rows), "errors": len(rows) - len(ok),
        "quotes_ok": sum(r["quotes"] for r in ok), "quotes_dropped": sum(len(r["quotes_rejected"]) for r in ok),
        "fields_matching": sum(r["fields_matching"] for r in ok), "fields_compared": sum(r["fields_compared"] for r in ok),
        "visits_with_same_program_statuses": sum(not r["program_status_diffs"] for r in ok),
        "visits_with_same_top3": sum(r["top3_same"] for r in ok),
        "median_seconds": sorted(r["seconds"] for r in ok)[len(ok) // 2] if ok else None,
    }
    Path(a.out).write_text(json.dumps({"summary": summary, "visits": rows}, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
