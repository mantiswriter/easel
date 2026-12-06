"""python3 -m unittest discover web/demo/tests  (no network, no LLM)"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract as X  # noqa: E402
import pipeline as P  # noqa: E402


class Demo(unittest.TestCase):
    def test_quotes_must_be_verbatim(self):
        t = "P: I have no insurance right now."
        out = X.verify(t, {"insurance": {"value": "none", "quote": "I have no insurance right now.", "confirm": False},
                           "age": {"value": "30", "quote": "I am thirty", "confirm": False},
                           "not_a_field": {"value": "x", "quote": None}})
        self.assertEqual(out["insurance"]["quote"], "I have no insurance right now.")
        self.assertFalse(out["insurance"]["confirm"])
        self.assertIsNone(out["age"]["quote"])           # paraphrase dropped
        self.assertTrue(out["age"]["confirm"])           # and flagged for the navigator
        self.assertNotIn("not_a_field", out)

    def test_every_sample_runs_end_to_end(self):
        self.assertGreaterEqual(len(X.SAMPLES), 27)
        for s in X.SAMPLES:
            ex = X.extract(s["transcript"], s["visit_date"])
            self.assertEqual(ex["mode"], "saved")
            for f, v in ex["fields"].items():
                if v["quote"]:
                    self.assertIn(v["quote"], s["transcript"], f"{s['id']}.{f}")
            r = P.run({k: v["value"] for k, v in ex["fields"].items()}, s["visit_date"])
            self.assertEqual(len(r["programs"]), 19)
            self.assertLessEqual(len(r["sites"]["top"]), 3)
            self.assertTrue(all(f["date"] >= s["visit_date"] for f in r["follow_ups"]))

    def test_demo_case(self):
        s = next(x for x in X.SAMPLES if x["id"] == "DEMO-01")
        r = P.run({k: v["value"] for k, v in X.extract(s["transcript"], s["visit_date"])["fields"].items()}, s["visit_date"])
        st = {p["program"]: p["status"] for p in r["programs"]}
        self.assertEqual(st["apple_health_pregnancy"], "eligible_now")
        self.assertEqual(st["paid_family_leave"], "needs_review")  # hours worked is no longer asked (2026-12-05)
        self.assertEqual(len(r["sites"]["top"]), 3)

    def test_edited_transcript_needs_live_mode(self):
        with self.assertRaises(LookupError):
            X.extract("C: hello", "2026-12-05", mode="saved")


if __name__ == "__main__":
    unittest.main()
