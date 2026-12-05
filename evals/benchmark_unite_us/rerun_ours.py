"""Re-run our recommender on the 26 cases after the gap-fill (Isaac, 2026-12-05).

Writes two top-3 files next to the original ours_top3.json (PR 10 recommender and data, kept as the baseline):
  ours_top3_pr11.json  current recommender and data with the three gap-fill sources removed (isolates their effect)
  ours_top3_v2.json    current recommender and data, gap-fill sources included
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVICES = ROOT / "data" / "services" / "out" / "services.json"
GAP_SOURCES = {"commerce_liheap", "dshs_cso", "statewide_lines"}


def run(services, out):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, str(ROOT / "data" / "services" / "recommend.py"), "--personas",
                        str(HERE / "cases_intake.csv"), "--services", str(services), "--out-dir", tmp,
                        "--examples", "SYN-AMB-01"], check=True, capture_output=True)
        (HERE / out).write_text(Path(tmp, "site_recs.json").read_text())


def main():
    svc = json.loads(SERVICES.read_text())
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump([s for s in svc if s["source_id"] not in GAP_SOURCES], f)
    run(f.name, "ours_top3_pr11.json")
    Path(f.name).unlink()
    run(SERVICES, "ours_top3_v2.json")
    print("wrote ours_top3_pr11.json, ours_top3_v2.json")


if __name__ == "__main__":
    main()
