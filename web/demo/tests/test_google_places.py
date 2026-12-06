"""python3 -m unittest discover web/demo/tests  (no network)"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import google_places as G  # noqa: E402

RAW = {
    "id": "ChIJtest", "rating": 4.3, "userRatingCount": 57, "googleMapsUri": "https://maps.google.com/?cid=1",
    "reviews": [{"rating": 5, "text": {"text": "Kind staff."}, "relativePublishTimeDescription": "a month ago",
                 "authorAttribution": {"displayName": "SYN Reviewer", "uri": "https://maps.google.com/u/1",
                                       "photoUri": "https://lh3.example/p.png"},
                 "googleMapsUri": "https://maps.google.com/r/1"}] * 7,
}


class GooglePlacesTest(unittest.TestCase):
    def test_shape_keeps_every_attribution(self):
        s = G.shape(RAW)
        self.assertEqual(s["attribution"], G.ATTRIBUTION)
        self.assertEqual(s["listing_url"], RAW["googleMapsUri"])
        self.assertEqual(len(s["reviews"]), G.MAX_REVIEWS)
        r = s["reviews"][0]
        for k in ("author", "author_url", "review_url", "when"):
            self.assertTrue(r[k], k)

    def test_no_key_or_no_counted_match_shows_nothing(self):
        boom = lambda *_: self.fail("must not call Google")  # noqa: E731
        self.assertIsNone(G.place_summary("svc:1", key="", fetch=boom, matches={"svc:1": "ChIJtest"}))
        self.assertIsNone(G.place_summary("svc:2", key="k", fetch=boom, matches={"svc:1": "ChIJtest"}))

    def test_only_auto_and_confirmed_are_shown(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.csv"
            p.write_text("service_id,place_id,status\n"
                         "a,P1,auto\nb,P2,confirmed\nc,P3,needs_review\nd,,rejected\ne,,no_match\n")
            self.assertEqual(G.counted_place_ids(p), {"a": "P1", "b": "P2"})

    def test_network_error_shows_nothing(self):
        def down(*_):
            raise OSError("offline")
        self.assertIsNone(G.place_summary("a", key="k", fetch=down, matches={"a": "P1"}))

    def test_key_is_not_in_the_result(self):
        s = G.place_summary("a", key="SECRET-KEY", fetch=lambda pid, k: RAW, matches={"a": "P1"})
        self.assertNotIn("SECRET-KEY", repr(s))

    def test_server_endpoint_shows_nothing_without_a_key(self):
        import os
        import server as S
        saved = os.environ.pop("GOOGLE_PLACES_API_KEY", None)
        try:
            # no reviews, only the reason (the card says so); never any Google content without a key
            self.assertIn(S.place_payload("/api/place?service_id=hrsa_health_centers:BPS-H80-005436"),
                          ({"status": "no_key"}, {"status": "no_match"}))
            self.assertEqual(S.place_payload("/api/place?"), {})
        finally:
            if saved is not None:
                os.environ["GOOGLE_PLACES_API_KEY"] = saved


class CardStatus(unittest.TestCase):
    """The card says why there is no community feedback instead of showing nothing."""
    def test_status_explains_missing_feedback(self):
        import os
        import server as S
        saved = os.environ.pop("GOOGLE_PLACES_API_KEY", None)
        try:
            self.assertEqual(S.place_payload("/api/place?service_id=nope:123"), {"status": "no_match"})
            sid = next(iter(G.counted_place_ids()))
            self.assertEqual(S.place_payload("/api/place?service_id=" + sid), {"status": "no_key"})
            self.assertEqual(S.place_payload("/api/place"), {})
        finally:
            if saved is not None:
                os.environ["GOOGLE_PLACES_API_KEY"] = saved


if __name__ == "__main__":
    unittest.main()
