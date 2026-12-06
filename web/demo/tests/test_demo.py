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


class NextStepsMatchPlaces(unittest.TestCase):
    def test_one_step_per_top_place_in_the_same_order(self):
        for s in X.PICKS:
            f = {k: (v.get("value") if isinstance(v, dict) else v) for k, v in s["fields"].items()}
            plan = P.run({k: v for k, v in f.items() if v}, s.get("visit_date"))
            self.assertEqual([n["service_id"] for n in plan["next_steps"]],
                             [t["service_id"] for t in plan["sites"]["top"]], s["id"])
            for n, t in zip(plan["next_steps"], plan["sites"]["top"]):
                if n["program"]:  # a program step is one the place runs and the client can apply for
                    runs = {x.split(": ")[0]: x.split(": ")[-1] for x in t["programs"]}
                    self.assertIn(runs.get(n["program"]["program"]), P.ACT_STATUS, s["id"])


class ReviewFlag(unittest.TestCase):
    def test_only_checked_google_matches_are_flagged(self):
        plan = P.run({"pregnancy_status": "pregnant", "zip": "98118", "help_wanted": "food"}, "2026-12-05")
        places = plan["sites"]["top"] + plan["sites"]["nearby"]
        self.assertTrue(any(t["has_reviews"] for t in places))
        for t in places:
            self.assertEqual(t["has_reviews"], t["service_id"] in P.REVIEWED)


class SourceNames(unittest.TestCase):
    def test_every_engine_source_has_a_plain_name(self):
        self.assertEqual(sorted(set(P.E.SRC) - set(P.SOURCE_NAMES)), [])

    def test_programs_show_names_not_ids(self):
        plan = P.run({"pregnancy_status": "pregnant", "zip": "98118", "help_wanted": "food"}, "2026-12-05")
        for prog in plan["programs"]:
            for src in prog["sources"]:
                self.assertNotEqual(src["name"], src["source_id"])


if __name__ == "__main__":
    unittest.main()


class ChildrenAges(unittest.TestCase):
    """Found by the DeepEval run: a postpartum draft said the baby was "6 weeks" and the engine crashed on it."""

    def test_baby_ages_in_weeks_or_months_are_zero_years(self):
        self.assertEqual(P.clean_ages("6 weeks"), "0")
        self.assertEqual(P.clean_ages("3 months"), "0")
        self.assertEqual(P.clean_ages("18 months; 3"), "1;3")
        self.assertEqual(P.clean_ages("2 years, 6 months"), "2")
        self.assertEqual(P.clean_ages("12 and 15"), "12;15")
        self.assertEqual(P.clean_ages("newborn"), "0")

    def test_nothing_is_guessed(self):
        self.assertEqual(P.clean_ages("not_sure"), "not_sure")
        self.assertEqual(P.clean_ages("a few"), "")
        self.assertEqual(P.clean_ages(""), "")

    def test_postpartum_plan_with_a_baby_in_weeks_runs(self):
        plan = P.run({"zip": "98405", "pregnancy_status": "postpartum", "children_ages": "6 weeks",
                      "insurance": "private", "help_wanted": "childcare"}, "2026-12-06")
        self.assertTrue(plan["programs"])
