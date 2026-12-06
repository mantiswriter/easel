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

    def test_classify_reviewers_rule(self):
        # at our address (same street address, or pin within 150 m): counts if the names agree, else a person checks
        self.assertEqual(M.classify(0.9, None, 1, True), "auto")
        self.assertEqual(M.classify(0.9, 40, 1), "auto")
        self.assertEqual(M.classify(0.0, None, 1, True), "needs_review")
        self.assertEqual(M.classify(0.2, 40, 1), "needs_review")
        # somewhere else: a person checks it if the names agree, otherwise it is not a match
        self.assertEqual(M.classify(0.9, 400, 1), "needs_review")
        self.assertEqual(M.classify(0.9, None, 1), "needs_review")
        self.assertEqual(M.classify(0.2, 400, 1), "no_match")
        self.assertEqual(M.classify(0.2, None, 1, False), "no_match")
        # a place two of our rows share always goes to a person
        self.assertEqual(M.classify(0.9, 40, 2), "needs_review")
        self.assertEqual(M.classify(0.9, None, 2, True), "needs_review")

    def test_address_match(self):
        s = {"address": "33710 9th Ave S. Suite 1", "zip": "98003", "city": "Federal Way"}
        self.assertTrue(M.address_match(s, "33710 9th Ave S #1, Federal Way, WA 98003, USA"))
        self.assertTrue(M.address_match(s, "33710 9th Avenue South, Federal Way, WA 98003, USA"))
        self.assertFalse(M.address_match(s, "33711 9th Ave S, Federal Way, WA 98003, USA"))   # number
        self.assertFalse(M.address_match(s, "33710 10th Ave S, Federal Way, WA 98003, USA"))  # street
        self.assertFalse(M.address_match(s, "33710 9th Ave N, Federal Way, WA 98003, USA"))   # direction
        self.assertFalse(M.address_match(s, "33710 9th Ave S, Tacoma, WA 98402, USA"))        # ZIP
        self.assertFalse(M.address_match(s, ""))
        no_zip = {"address": "507 North Nanum Street, Suite 102", "zip": None, "city": "Ellensburg"}
        self.assertTrue(M.address_match(no_zip, "507 N Nanum St #102, Ellensburg, WA 98926, USA"))
        lead = {"address": "East Jefferson County Campus 202 Eisenhower Ave", "zip": "98368"}
        self.assertTrue(M.address_match(lead, "202 Eisenhower Ave, Port Townsend, WA 98368, USA"))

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

    def _with_tmp_out(self, fn):
        with tempfile.TemporaryDirectory() as d:
            old = M.OUT
            M.OUT = Path(d) / "place_matches.csv"
            try:
                return fn()
            finally:
                M.OUT = old

    def test_google_error_midway_keeps_lookups_already_made(self):
        sites = [{"id": f"s{i}", "name": f"Clinic {i}", "org": "", "address": "1 Main St", "city": "Seattle",
                  "zip": "98118", "lat": 47.5, "lon": -122.3} for i in range(3)]
        calls = []

        def fake_search(key, query, lat=None, lon=None):
            calls.append(query)
            if len(calls) == 3:
                raise SystemExit("Google refused the request (HTTP 500)")
            return {"id": f"P{len(calls)}", "displayName": {"text": query.split(",")[0]},
                    "location": {"latitude": 47.5, "longitude": -122.3}}

        def run():
            saved = (M.search, M.load_services, M.api_key, M.time.sleep)
            M.search, M.load_services, M.api_key = fake_search, lambda *a: sites, lambda: "k"
            M.time.sleep = lambda s: None
            try:
                with self.assertRaises(SystemExit):
                    M.main(["match"])
                return M.read_matches()
            finally:
                M.search, M.load_services, M.api_key, M.time.sleep = saved
        rows = self._with_tmp_out(run)
        self.assertEqual(sorted(rows), ["s0", "s1"])
        self.assertEqual({r["status"] for r in rows.values()}, {"auto"})

    def test_match_applies_the_rule_and_stores_no_place_for_a_non_match(self):
        site = lambda i, name: {"id": f"s{i}", "name": name, "org": "", "address": f"{i}00 Main St",  # noqa: E731
                                "city": "Seattle", "zip": "98118", "lat": None, "lon": None}
        sites = [site(1, "Clinic One"), site(2, "Clinic Two"), site(3, "Clinic Three")]
        google = {"Clinic One": ("Corner Pharmacy", "100 Main St, Seattle, WA 98118, USA"),   # other name, our address
                  "Clinic Two": ("Clinic Two", "999 Pine St, Seattle, WA 98118, USA"),       # our name, other address
                  "Clinic Three": ("Corner Pharmacy", "999 Pine St, Seattle, WA 98118, USA")}  # neither

        def fake_search(key, query, lat=None, lon=None):
            name, addr = google[query.split(",")[0]]
            return {"id": "P_" + query.split(",")[0], "displayName": {"text": name}, "formattedAddress": addr}

        def run():
            saved = (M.search, M.load_services, M.api_key, M.time.sleep)
            M.search, M.load_services, M.api_key = fake_search, lambda *a: sites, lambda: "k"
            M.time.sleep = lambda s: None
            try:
                M.main(["match"])
                return M.read_matches()
            finally:
                M.search, M.load_services, M.api_key, M.time.sleep = saved
        rows = self._with_tmp_out(run)
        self.assertEqual(rows["s1"]["status"], "needs_review")
        self.assertIn("names differ", rows["s1"]["review_note"])
        self.assertEqual(rows["s2"]["status"], "needs_review")
        self.assertEqual((rows["s3"]["status"], rows["s3"]["place_id"]), ("no_match", ""))

    def test_review_asks_once_per_shared_listing(self):
        mk = lambda sid, pid: {"service_id": sid, "zip": "98118", "place_id": pid, "name_score": "0.9",  # noqa: E731
                               "distance_m": "", "shared_count": "", "status": "needs_review",
                               "matched_on": M.date.today().isoformat(), "reviewed_by": "", "review_note": ""}
        sites = [{"id": f"s{i}", "name": f"Program {i}", "address": "1 Main St", "city": "Seattle", "zip": "98118"}
                 for i in range(1, 6)]
        answers = iter(["1 3", "y open on weekends", "9"])   # listing A: pick 1 and 3; B: yes with a note; C: bad

        def run():
            M.write_matches({"s1": mk("s1", "A"), "s2": mk("s2", "A"), "s3": mk("s3", "A"),
                             "s4": mk("s4", "B"), "s5": mk("s5", "C")})
            saved = (M.details, M.load_services, M.api_key, M.SERVICES_JSON)
            tmp = Path(tempfile.mkdtemp()) / "services.json"
            tmp.write_text(M.json.dumps(sites))
            M.details, M.load_services, M.api_key, M.SERVICES_JSON = (
                lambda *a: {"displayName": {"text": "X"}}, lambda *a: sites, lambda: "k", tmp)
            import builtins
            real_input, builtins.input = builtins.input, lambda *a: next(answers)
            try:
                M.main(["review", "--by", "MB"])
                return M.read_matches()
            finally:
                builtins.input = real_input
                M.details, M.load_services, M.api_key, M.SERVICES_JSON = saved
        rows = self._with_tmp_out(run)
        self.assertEqual([rows[k]["status"] for k in ("s1", "s2", "s3")], ["confirmed", "rejected", "confirmed"])
        self.assertEqual(rows["s2"]["place_id"], "")
        self.assertEqual((rows["s4"]["status"], rows["s4"]["review_note"]), ("confirmed", "open on weekends"))
        self.assertEqual(rows["s5"]["status"], "needs_review")   # "9" is not a choice: nothing saved

    def test_redo_drops_only_the_chosen_answers(self):
        mk = lambda sid, st, by: {"service_id": sid, "zip": "98118", "place_id": "P" if st == "confirmed" else "",  # noqa: E731
                                  "name_score": "1", "distance_m": "", "shared_count": "", "status": st,
                                  "matched_on": "2026-12-05", "reviewed_by": by, "review_note": ""}
        sites = [{"id": f"s{i}", "name": f"Clinic {c}", "address": "1 Main St"} for i, c in enumerate("ABCD", 1)]

        def run():
            M.write_matches({"s1": mk("s1", "confirmed", "MB"), "s2": mk("s2", "rejected", "MB"),
                             "s3": mk("s3", "confirmed", "IS"), "s4": mk("s4", "auto", "")})
            saved = (M.load_services, M.SERVICES_JSON)
            tmp = Path(tempfile.mkdtemp()) / "services.json"
            tmp.write_text(M.json.dumps(sites))
            M.load_services, M.SERVICES_JSON = (lambda *a: sites), tmp
            import builtins
            real_input, builtins.input = builtins.input, lambda *a: "2"
            try:
                M.main(["redo", "--by", "MB"])   # lists Clinic A (1) and Clinic B (2); only MB's answers
                return M.read_matches()
            finally:
                builtins.input = real_input
                M.load_services, M.SERVICES_JSON = saved
        rows = self._with_tmp_out(run)
        self.assertEqual(sorted(rows), ["s1", "s3", "s4"])

    def test_refresh_keeps_a_persons_answers(self):
        sites = [{"id": k} for k in ("a", "b", "c", "d")]
        rows = {"a": {"status": "confirmed"}, "b": {"status": "rejected"}, "c": {"status": "needs_review"}}
        self.assertEqual([s["id"] for s in M.todo_for(sites, rows, refresh=True)], ["c", "d"])
        self.assertEqual([s["id"] for s in M.todo_for(sites, rows, refresh=False)], ["d"])

    def test_google_distance_kept_only_while_review_needs_it(self):
        base = {"zip": "98118", "name_score": "0.3", "distance_m": "40", "matched_on": "2026-12-05",
                "reviewed_by": "", "review_note": ""}

        def run():
            M.write_matches({"a": dict(base, service_id="a", place_id="P1", status="needs_review"),
                             "b": dict(base, service_id="b", place_id="P2", status="confirmed", reviewed_by="MB"),
                             "c": dict(base, service_id="c", place_id="P3", status="auto")})
            return M.read_matches()
        rows = self._with_tmp_out(run)
        self.assertEqual(rows["a"]["distance_m"], "40")
        self.assertEqual(rows["b"]["distance_m"], "")
        self.assertEqual(rows["c"]["distance_m"], "")

    def test_stale_ids_are_the_deleted_services(self):
        rows = {"a": {}, "b": {}, "c": {}}
        self.assertEqual(M.stale_ids(rows, [{"id": "a"}, {"id": "c"}, {"id": "z"}]), ["b"])

    def test_committed_matches_point_at_live_services(self):
        services = M.json.loads(M.SERVICES_JSON.read_text(encoding="utf-8"))
        self.assertEqual(M.stale_ids(M.read_matches(), services), [])   # run `prune` after a rebuild

    def test_zip_centers_match_the_recommender(self):
        sys.path.insert(0, str(HERE.parents[1]))
        import recommend as R
        services = M.json.loads(M.SERVICES_JSON.read_text(encoding="utf-8"))
        ours, theirs = M.Locator(services), R.Places(services, frozen=True)
        for z in M.FOCUS_ZIPS:
            self.assertAlmostEqual(ours.zip[z][0], theirs.zip[z][0], places=6)
            self.assertAlmostEqual(ours.zip[z][1], theirs.zip[z][1], places=6)

    def test_radius_contains_the_zip_and_more(self):
        services = M.json.loads(M.SERVICES_JSON.read_text(encoding="utf-8"))
        inside = M.areas(services, M.FOCUS_ZIPS)
        near = M.areas(services, M.FOCUS_ZIPS, radius_mi=10)
        for z in M.FOCUS_ZIPS:
            self.assertGreater(len(near[z]), len(inside[z]))
            # every in-ZIP site with a point near the center is inside the radius
            loc = M.Locator(services)
            by_id = {s["id"]: s for s in services}
            for i in inside[z]:
                pt = loc.site(by_id[i])
                if pt and M.meters(*loc.zip[z], *pt) <= 16093:
                    self.assertIn(i, near[z])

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
