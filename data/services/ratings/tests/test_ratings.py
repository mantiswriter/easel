import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_ratings as br  # noqa: E402


class RatingsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.services = json.loads(br.SERVICES_JSON.read_text(encoding="utf-8"))
        cls.rows = br.build(cls.services)

    def test_early_entry_matches_hrsa_definition(self):
        # Yakima Valley Farm Workers Clinic, UDS 2025 Table 6B: (3157 + 357) / 4243
        r = {"L6": "4243", "L7a": "3157", "L7b": "357", "ref_only": "False"}
        self.assertEqual(br.prenatal(r)["early_entry_pct"], 82.8)

    def test_suppressed_cell_gives_lower_bound_only(self):
        p = br.prenatal({"L6": "1076", "L7a": "857", "L7b": "--", "ref_only": "False"})
        self.assertNotIn("early_entry_pct", p)
        self.assertEqual(p["early_entry_pct_at_least"], 79.6)

    def test_every_hrsa_site_maps_to_a_grant(self):
        _, name_to_grant = br.load_hrsa()
        orgs = {" ".join((s.get("org") or "").upper().split()) for s in self.services
                if s["source_id"] == "hrsa_health_centers"}
        self.assertEqual(orgs - set(name_to_grant), set())

    def test_rows_only_for_matching_sources(self):
        ids = {s["id"]: s["source_id"] for s in self.services}
        for r in self.rows:
            self.assertIn(ids[r["service_id"]], ("hrsa_health_centers", "dcyf_child_care"))
            self.assertIn(r["source_id"], {s["id"] for s in br.SOURCES})

    def test_no_review_text_fields(self):
        for r in self.rows:
            self.assertFalse({"review", "review_text", "comment", "quote"} & set(r["details"]))

    def test_early_achievers_levels_are_known_values(self):
        vals = {r["value"] for r in self.rows if r["rating_type"] == "early_achievers"}
        self.assertTrue(vals <= {None, "2", "3", "3+", "4", "5"}, vals)


if __name__ == "__main__":
    unittest.main()
