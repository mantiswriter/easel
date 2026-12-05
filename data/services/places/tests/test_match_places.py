"""python3 -m unittest discover -s data/services/places/tests  (no network)"""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import match_places as M  # noqa: E402


class MatchPlacesTest(unittest.TestCase):
    def test_name_score(self):
        self.assertEqual(M.name_score(["ICHS - Holly Park Medical & Dental Clinic"], "ICHS Holly Park Medical & Dental Clinic"), 1.0)
        self.assertGreaterEqual(M.name_score(["WIC - Yakima Neighborhood Health", "Yakima Neighborhood Health Services"],
                                             "Yakima Neighborhood Health Services"), 0.5)
        self.assertLess(M.name_score(["Apple Health pregnancy coverage"], "Washington State Health Care Authority"), 0.5)

    def test_classify_needs_close_pin_and_matching_name(self):
        self.assertEqual(M.classify(0.9, 40, 1), "auto")
        self.assertEqual(M.classify(0.9, 400, 1), "needs_review")   # pin too far
        self.assertEqual(M.classify(0.2, 40, 1), "needs_review")    # names disagree
        self.assertEqual(M.classify(0.9, None, 1), "needs_review")  # we have no coordinates
        self.assertEqual(M.classify(0.9, 40, 2), "needs_review")    # shared with another row

    def test_meters(self):
        self.assertAlmostEqual(M.meters(47.5, -122.3, 47.5, -122.3), 0)
        self.assertAlmostEqual(M.meters(47.5, -122.3, 47.501, -122.3), 111, delta=2)

    def test_shared_place_is_demoted_and_only_ids_are_written(self):
        with tempfile.TemporaryDirectory() as d:
            old = M.OUT
            M.OUT = Path(d) / "place_matches.csv"
            try:
                base = {"zip": "98118", "name_score": "1.0", "distance_m": "20", "matched_on": "2026-12-05",
                        "reviewed_by": "", "review_note": ""}
                M.write_matches({"a": dict(base, service_id="a", place_id="P1", status="auto"),
                                 "b": dict(base, service_id="b", place_id="P1", status="auto"),
                                 "c": dict(base, service_id="c", place_id="P2", status="auto")})
                rows = {r["service_id"]: r for r in csv.DictReader(M.OUT.open())}
            finally:
                M.OUT = old
        self.assertEqual(rows["a"]["status"], "needs_review")
        self.assertEqual(rows["b"]["shared_count"], "2")
        self.assertEqual(rows["c"]["status"], "auto")
        self.assertEqual(list(rows["c"]), M.FIELDS)   # no Google names, addresses, ratings or reviews

    def test_focus_zips_have_sites(self):
        sites = M.load_services(M.FOCUS_ZIPS)
        self.assertEqual({s["zip"] for s in sites}, set(M.FOCUS_ZIPS))

    def test_no_key_stops_before_any_call(self):
        import os
        saved = os.environ.pop("GOOGLE_PLACES_API_KEY", None)
        try:
            with self.assertRaises(SystemExit):
                M.api_key()
        finally:
            if saved is not None:
                os.environ["GOOGLE_PLACES_API_KEY"] = saved


if __name__ == "__main__":
    unittest.main()
