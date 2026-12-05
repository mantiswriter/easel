"""Assemble the three top-3 lists per case (ours, Unite Us as-is, Unite Us navigator-picked) into items.json."""
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
SVC = {s["id"]: s for s in json.loads((HERE.parents[1] / "data/services/out/services.json").read_text())}
# Usage: assemble.py [ours_file suffix], e.g. assemble.py ours_top3_v2.json _v2 (default: the baseline ours_top3.json)
OURS_FILE, SUFFIX = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("ours_top3.json", "")
ours = {r["persona_id"].replace("SYN-", ""): r for r in json.loads((HERE / OURS_FILE).read_text())}
picks = [json.loads(l) for l in (HERE / "uniteus_picks.jsonl").read_text().splitlines()]
items = []
for cid, r in sorted(ours.items()):
    for i, t in enumerate(r["top"][:3]):
        s = SVC.get(t["service_id"], {})
        dist = t["distance_km"]
        items.append(dict(case_id=cid, tool="ours", rank=i + 1, name=t["name"], org=t["org"] or "",
                          distance_km=None if dist is None else round(dist, 1),
                          remote=bool(t["modality"]) and "in_person" not in t["modality"],
                          phone=bool(t["phone"]), hours=bool(t["hours"]), address=bool(t["address"]),
                          languages=", ".join(s.get("languages") or []), services="; ".join(t["needs_met"]),
                          eligibility_text="", source=t["source_name"] or "", url=t["url"] or "",
                          source_url=t["source_url"] or ""))
    for tool, key in (("uniteus_raw", "raw"), ("uniteus_nav", "nav")):
        got = [p[key] for p in picks if p["case_id"] == cid and p[key]][:3]
        for i, it in enumerate(got):
            mi = it["distance"].replace(" mi", "")
            items.append(dict(case_id=cid, tool=tool, rank=i + 1, name=it["name"], org=it["org"],
                              distance_km=round(float(mi) * 1.609, 1) if mi else None, remote=False,
                              phone=it["phone"] == "y", hours=it["hours"] == "y", address=bool(mi),
                              languages=it["languages"], services=it["services"], eligibility_text=it["eligibility_text"],
                              source="Unite Us listing (Kaiser directory)", url="", source_url="",
                              listing_id=it["listing_id"]))
(HERE / f"items{SUFFIX}.json").write_text(json.dumps(items, indent=1) + "\n")
print(len(items))
