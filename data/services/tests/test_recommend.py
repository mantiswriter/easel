"""Run: python3 -m unittest discover -s data/services/tests -v   (from the repo root)"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import recommend as rc  # noqa: E402
from lib.schema import make_record, prog  # noqa: E402


def site(id, tags, lat=47.60, lon=-122.33, zip="98101", county="King", programs=(), **kw):
    return make_record(id=id, name=id, service_tags=list(tags), programs=list(programs), address="1 Main St",
                       city="Seattle", zip=zip, county=county, lat=lat, lon=lon, phone="(206) 555-0100",
                       source_id="t", source_name="t", source_publisher="t", source_url="https://example.org",
                       retrieved_at="2026-12-04", license="x", modality=["in_person"], **kw)


def persona(**kw):
    p = {"persona_id": "SYN-T-1", "county": "King", "zip": "98101", "language": "English", "transport": "public_transit",
         "help_wanted": "food", "lgbtq_affirming": "no_preference", "children_ages": ""}
    for k in rc.PREFIX.values():
        p.update({f"{k}_status": "not_eligible", f"{k}_note": f"{k} rule says no", f"{k}_sources": f"rule-{k.lower()}"})
    p.update(kw)
    return p


class TestRecommend(unittest.TestCase):
    def setUp(self):
        self.services = [
            site("wic_near", ["wic_clinic"], programs=[prog("wic", "delivers")]),
            site("food_far", ["food_bank"], lat=47.90, lon=-122.33, zip="98201", county="Snohomish"),
            site("food_near", ["food_bank"], lat=47.61, lon=-122.33, cost="free"),
            site("fridge_lgbtq", ["community_fridge"], lat=47.62, lon=-122.33, fit_tags=["lgbtq_affirming"]),
            site("aian", ["aian_head_start", "early_head_start"], programs=[prog("early_head_start", "delivers")]),
            make_record(id="line", name="line", service_tags=["perinatal_mental_health", "statewide"], service_area=["statewide"],
                        phone="(800) 555-0100", modality=["phone"], source_id="t", source_name="t", source_publisher="t",
                        source_url="https://example.org", retrieved_at="2026-12-04", license="x"),
        ]
        self.places = rc.Places(self.services)

    def test_clearly_ineligible_site_is_excluded_with_rule(self):
        r = rc.recommend(persona(), self.services, self.places)
        names = [t["service_id"] for t in r["top"]]
        self.assertNotIn("wic_near", names)
        wic = next(e for e in r["excluded"] if e["program"] == "wic")
        self.assertEqual((wic["sites"], wic["rule_ids"]), (1, ["rule-wic"]))

    def test_eligible_program_site_ranks_and_near_beats_far(self):
        r = rc.recommend(persona(WIC_status="eligible_now"), self.services, self.places)
        self.assertEqual(r["top"][0]["service_id"], "wic_near")
        ids = [t["service_id"] for t in r["top"]]
        self.assertNotIn("food_far", ids)  # 33 km is past the transit limit

    def test_unknown_never_excludes_and_fit_adds(self):
        r = rc.recommend(persona(lgbtq_affirming="required"), self.services, self.places)
        self.assertEqual(r["top"][0]["service_id"], "fridge_lgbtq")
        self.assertIn("LGBTQ+ affirming", r["top"][0]["why"])

    def test_tribal_and_unasked_needs(self):
        r = rc.recommend(persona(help_wanted="childcare;emotional_support"), self.services, self.places)
        ids = [t["service_id"] for t in r["top"]]
        self.assertNotIn("aian", ids)
        self.assertIn("line", ids)
        self.assertIn("childcare", r["no_eligible_site"])

    def test_deterministic(self):
        a = rc.recommend(persona(), self.services, self.places)
        b = rc.recommend(persona(), list(self.services), rc.Places(self.services))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
