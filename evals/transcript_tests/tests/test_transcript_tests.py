"""Checks the test set itself: cases valid, generated files current, and the scorer behaves.

Run: python3 -m unittest discover evals/transcript_tests/tests   (needs node for the scorer checks)
"""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
GOLD = json.loads((HERE / "expected" / "expected.json").read_text())
NS = "not stated"

NODE = r"""
const C = require(process.argv[1]); const d = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = d.jobs.map(j => C.scoreCase(d.fields, d.cases[j.id], j.reply).summary);
console.log(JSON.stringify(out));
"""


def score(jobs):
    data = {"fields": GOLD["fields"], "cases": {c["id"]: c for c in GOLD["cases"]}, "jobs": jobs}
    r = subprocess.run(["node", "-e", NODE, str(HERE / "compare.js")], input=json.dumps(data),
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def reply(case, override=None):
    f = {k: {"value": e["value"], "quote": e.get("quote", "")} for k, e in case["expected"].items()}
    f.update(override or {})
    return json.dumps({"case_id": case["id"], "fields": f})


class BuildTest(unittest.TestCase):
    def test_generated_files_current(self):
        r = subprocess.run(["python3", str(HERE / "build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_synthetic_and_varied(self):
        cases = GOLD["cases"]
        self.assertGreaterEqual(len(cases), 40)
        counties = {c["expected"]["county"]["value"] for c in cases} - {NS}
        self.assertGreaterEqual(len(counties), 10)
        for c in cases:
            self.assertTrue(json.loads((HERE / "cases" / f"{c['id']}.json").read_text())["synthetic"])


@unittest.skipUnless(shutil.which("node"), "node not installed")
class ScorerTest(unittest.TestCase):
    def test_expected_answers_score_100(self):
        res = score([{"id": c["id"], "reply": reply(c)} for c in GOLD["cases"]])
        for s in res:
            self.assertEqual(s["accuracy"], 100, s)
            self.assertEqual(s["bad_quotes"], 0, s)

    def test_all_not_stated_never_made_up(self):
        for c in GOLD["cases"]:
            ns_ok = sum(1 for e in c["expected"].values() if e["value"] == NS or NS in e.get("accept", []))
            (s,) = score([{"id": c["id"], "reply": json.dumps({"fields": {}})}])
            self.assertEqual(s["made_up"], 0)
            self.assertEqual(s["match"], ns_ok, c["id"])
            self.assertEqual(s["missing_fields"], len(GOLD["fields"]))

    def test_rules(self):
        c = {x["id"]: x for x in GOLD["cases"]}
        cases = [
            # wrong code, made-up value, bad quote
            ("NEW-08", {"insurance": {"value": "medicaid", "quote": "Apple Health"}}, dict(made_up=1, bad_quotes=1)),
            ("AMB-03", {"insurance": {"value": "private", "quote": "No."}}, dict(wrong=1)),
            # due date within 14 days is a match; 20 days off is wrong
            ("AMB-03", {"due_date": {"value": "2027-07-12", "quote": ""}}, dict(wrong=0)),
            ("AMB-03", {"due_date": {"value": "2027-07-25", "quote": ""}}, dict(wrong=1)),
            # optional list items allowed, other extras not
            ("AMB-04", {"help_wanted": {"value": ["emotional_support", "utilities"], "quote": ""}}, dict(wrong=0)),
            ("AMB-04", {"help_wanted": {"value": "emotional_support;food", "quote": ""}}, dict(wrong=1)),
            # money within 5%; biweekly x2 accepted
            ("NEW-14", {"income_earned_monthly": {"value": "$5,600", "quote": ""}}, dict(wrong=0)),
            # missed: value expected, reply says not stated
            ("NEW-06", {"immigration_status": {"value": "not stated", "quote": ""}}, dict(missed=1)),
            # alternate accepted answer
            ("NEW-15", {"pregnancy_status": {"value": "postpartum", "quote": ""}}, dict(wrong=0)),
            # ages in any order, as a string
            ("AMB-01", {"children_ages": {"value": "11;8;5;2", "quote": ""}}, dict(wrong=0)),
        ]
        res = score([{"id": cid, "reply": reply(c[cid], o)} for cid, o, _ in cases])
        for (cid, o, want), s in zip(cases, res):
            for k, v in want.items():
                self.assertEqual(s[k], v, (cid, o, s))


if __name__ == "__main__":
    unittest.main()
