"""The client's ranked priorities (priority_needs): order the top 3 and give each top priority a place when one exists."""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import pipeline as P  # noqa: E402

CASE = json.loads((HERE / "samples" / "easel" / "EASEL-01.json").read_text())
BASE = {k: v[0] for k, v in CASE["fields"].items()}


def run(priority):
    return P.run(dict(BASE, priority_needs=priority), "2026-12-05")


class Priorities(unittest.TestCase):
    def test_no_ranking_changes_nothing(self):
        a, b = P.run(BASE, "2026-12-05"), run("")
        self.assertEqual([t["service_id"] for t in a["sites"]["top"]], [t["service_id"] for t in b["sites"]["top"]])
        self.assertEqual(b["sites"]["priorities"], [])

    def test_first_priority_gets_a_place_and_comes_first(self):
        top = run("food;housing")["sites"]["top"]
        self.assertIn("food", top[0]["needs_met"])
        self.assertEqual(top[0]["priority_rank"], 1)

    def test_top_three_priorities_covered_when_possible(self):
        top = run("housing;food;transportation")["sites"]["top"]
        covered = {n for t in top for n in t["needs_met"]}
        self.assertTrue({"housing", "food", "transportation"} <= covered)
        self.assertEqual([t["priority_rank"] for t in top], [1, 2, 3])

    def test_only_asked_needs_count(self):
        self.assertEqual(run("dental;food")["sites"]["priorities"], ["food"])  # dental wasn't asked for

    def test_swapped_in_places_come_from_the_eligible_pool(self):
        r = run("pet_care")
        pool = {t["service_id"] for t in r["sites"]["nearby"]}
        for t in r["sites"]["top"]:
            if t.get("priority_swap"):
                self.assertIn(t["service_id"], pool)

    def test_next_steps_follow_her_order(self):
        steps = run("emotional_support;transportation;food")["top_steps"]
        self.assertEqual([s["for_need"] for s in steps], ["emotional_support", "transportation", "food"])
        self.assertEqual([s["priority_rank"] for s in steps], [1, 2, 3])

    def test_next_steps_skip_needs_no_program_covers(self):
        steps = run("housing;pet_care;food;transportation")["top_steps"]
        self.assertNotIn("pet_care", [s["for_need"] for s in steps])  # no program covers pet care
        self.assertEqual([s["for_need"] for s in steps], ["housing", "food", "transportation"])

    def test_places_and_steps_share_the_ranking(self):
        r = run("housing;food;transportation")
        self.assertEqual([t["priority_rank"] for t in r["sites"]["top"]], [s["priority_rank"] for s in r["top_steps"]])


if __name__ == "__main__":
    unittest.main()
