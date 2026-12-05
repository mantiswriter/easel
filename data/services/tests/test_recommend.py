"""Run: python3 -m unittest discover -s data/services/tests -v   (from the repo root)"""
from __future__ import annotations

import json
import sys
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import recommend as rc  # noqa: E402
from lib.taxonomy import DISABILITY_OF_SOURCE_TEXT  # noqa: E402
from lib.schema import make_record, prog  # noqa: E402


def site(id, tags, lat=47.60, lon=-122.33, zip="98101", county="King", programs=(), **kw):
    n = zlib.crc32(id.encode()) % 10000  # each test site is its own place (distinct address and phone)
    return make_record(id=id, name=id, service_tags=list(tags), programs=list(programs), address=f"{n} Main St",
                       city="Seattle", zip=zip, county=county, lat=lat, lon=lon, phone=f"(206) 555-{n:04d}",
                       source_id="t", source_name="t", source_publisher="t", source_url="https://example.org",
                       retrieved_at="2026-12-04", license="x", **{"modality": ["in_person"], **kw})


def persona(**kw):
    p = {"persona_id": "SYN-T-1", "county": "King", "zip": "98101", "language": "English", "transport": "public_transit",
         "help_wanted": "food", "lgbtq_affirming": "no_preference", "children_ages": ""}
    for k in rc.PREFIX.values():
        p.update({f"{k}_status": "not_eligible", f"{k}_note": f"{k} rule says no", f"{k}_sources": f"rule-{k.lower()}"})
    p.update(kw)
    return p


class TestBurden(unittest.TestCase):
    def test_unknown_is_not_easy(self):
        from lib import burden
        r = burden.apply(site("x", ["food_bank"]))
        self.assertEqual(r["burden_score"], 0)
        self.assertEqual(r["access_badges"], [])
        self.assertEqual(r["burden_inputs"]["walk_in"]["value"], "unknown")
        r = burden.apply(site("y", ["food_bank"], access_mode="walk_in", id_required="no", cost="free",
                              hours="Saturdays and Sundays, 5:30 pm"))
        self.assertEqual(set(r["access_badges"]), {"Walk-in, no appointment", "No ID needed", "Free or sliding fee",
                                                   "Evening or weekend hours"})
        self.assertEqual(r["burden_score"], round(100 * 4 / 7))
        for h, want in [("24 hours/week", "unknown"), ("Wed 2-5 pm", "unknown"), ("Mon 9am-3pm; closed Sat, Sun", "unknown"),
                        ("Wed 12pm-7pm", "yes"), ("Saturday 9 am-1 pm", "yes"), ("24 hours a day, 7 days a week", "yes"),
                        ("Thursday 4:00-6:45 pm", "yes")]:
            self.assertEqual(burden.factors(site("h", ["food_bank"], hours=h))["evening_weekend"][0], want, h)
        r = burden.apply(site("z", ["food_bank"], access_mode="referral_only"))
        self.assertEqual(r["burden_inputs"]["walk_in"]["value"], "no")


class TestEvidence(unittest.TestCase):
    def claim(self, **kw):
        c = {"service_id": "fb", "field": "id_required", "value": "no", "quote": "No ID required.",
             "url": "https://foodbank.example/visit", "confidence": "high", "_line": 1,
             "check": {"quote_found": True, "robots_ok": True, "checked_at": "2026-12-04"}}
        c.update(kw)
        return c

    def rec(self):
        return site("fb", ["food_bank"], url="https://www.foodbank.example/")

    def test_accept_only_verified_own_site_claims(self):
        from lib import evidence
        cases = [
            (self.claim(), "no"),
            (self.claim(check={"quote_found": False, "robots_ok": True}), None),
            (self.claim(check=None), None),
            (self.claim(url="https://directory.example/fb"), None),
            (self.claim(check={"quote_found": True, "robots_ok": False}), None),
            (self.claim(value="maybe"), None),
            (self.claim(confidence="low"), None),
        ]
        for c, want in cases:
            r = self.rec()
            rep = evidence.apply([r], [c])
            self.assertEqual(r["id_required"], want, c)
            if want is None and c["confidence"] != "low":
                self.assertEqual(len(rep["rejected"]), 1, c)

    def test_low_confidence_kept_as_pending_evidence(self):
        from lib import evidence
        r = self.rec()
        rep = evidence.apply([r], [self.claim(confidence="low")])
        self.assertEqual(rep["pending_review"], 1)
        self.assertTrue(r["evidence"]["id_required"][0]["needs_human_review"])

    def test_list_merge_and_no_overwrite(self):
        from lib import evidence
        r = self.rec()
        r["cost"] = "sliding_scale"
        evidence.apply([r], [self.claim(field="languages", value=["Spanish", "Somali"], quote="Hablamos español"),
                             self.claim(field="cost", value="free", quote="free")])
        self.assertEqual(r["languages"], ["Spanish", "Somali"])
        self.assertEqual(r["cost"], "sliding_scale")  # source value wins
        r2 = evidence.strip_applied(r)
        self.assertEqual(r2["languages"], [])

    def test_org_wide_claims(self):
        from lib import evidence
        a = site("a", ["health_center"], org="Clinic Co", url="https://clinic.example/a")
        b = site("b", ["health_center"], org="Clinic Co", url="https://www.clinic.example/b")
        c = site("c", ["health_center"], org="Clinic Co", url=None)
        base = self.claim(field="languages", value=["Spanish"], quote="Se habla español", url="https://clinic.example/lang")
        base.pop("service_id")
        rep = evidence.apply([a, b, c], [{**base, "org": "Clinic Co"}])
        self.assertEqual((a["languages"], b["languages"], c["languages"]), (["Spanish"], ["Spanish"], []))
        self.assertEqual(rep["accepted"], 2)
        rep = evidence.apply([a], [{**base, "org": "Clinic Co", "field": "hours", "value": "9-5"}])
        self.assertEqual(rep["accepted"], 0)
        self.assertIn("per site", rep["rejected"][0]["why"][0])

    def test_quote_normalizer(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evidence"))
        import check
        self.assertIn(check.norm("We don’t   ask for ID"), check.page_text(b"<p>We don&#8217;t <b>ask</b>\n for ID</p>"))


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
        mshs = site("mshs", ["migrant_seasonal_head_start", "early_head_start"], programs=[prog("early_head_start", "delivers")])
        r2 = rc.recommend(persona(help_wanted="childcare", EHS_status="eligible_now", children_ages="1"), self.services + [mshs],
                          rc.Places(self.services + [mshs]))
        self.assertNotIn("mshs", [t["service_id"] for t in r2["top"]])
        self.assertIn("line", ids)
        self.assertIn("childcare", r["no_eligible_site"])

    def test_delivery_only_program_and_out_of_area_remote(self):
        mss = site("mss", ["pregnant_postpartum_program", "parenting_support"], programs=[prog("first_steps", "delivers")])
        group = make_record(id="thurston_group", name="g", service_tags=["peer_support", "parenting_support"],
                            county="Thurston", service_area=["Thurston"], modality=["virtual"], source_id="t",
                            source_name="t", source_publisher="t", source_url="https://example.org",
                            retrieved_at="2026-12-04", license="x")
        svc = self.services + [mss, group]
        p = persona(help_wanted="pregnancy_and_parenting_support", pregnancy_status="pregnant")
        r = rc.recommend(p, svc, rc.Places(svc))
        ids = [t["service_id"] for t in r["top"]]
        self.assertNotIn("mss", ids)  # First Steps not eligible
        self.assertNotIn("thurston_group", ids)  # online group for another county
        r2 = rc.recommend(dict(p, FS_status="eligible_now"), svc, rc.Places(svc))
        self.assertIn("mss", [t["service_id"] for t in r2["top"]])

    def test_survivor_services_only_with_safety_need(self):
        dv = site("dv", ["domestic_violence", "emergency_shelter"], cost="free")
        services = self.services + [dv]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="housing"), services, places)
        self.assertNotIn("dv", [t["service_id"] for t in r["top"]])
        r = rc.recommend(persona(help_wanted="housing", risk_factors="intimate_partner_violence"), services, places)
        self.assertEqual(r["top"][0]["service_id"], "dv")

    def test_gap_sites_serve_only_their_own_need(self):
        line = lambda i, tags, progs: make_record(  # noqa: E731
            id=i, name=i, service_tags=tags, programs=progs, service_area=["statewide"], phone="(800) 555-0101",
            modality=["phone"], source_id="t", source_name="t", source_publisher="t", source_url="https://example.org",
            retrieved_at="2026-12-04", license="x")
        services = self.services + [
            line("lifeline", ["phone_internet_help", "statewide"], [prog("lifeline", "enrollment_help")]),
            site("liheap", ["energy_assistance"], programs=[prog("liheap", "delivers")]),
            line("pfml", ["paid_leave", "statewide"], [prog("paid_family_leave", "delivers")]),
            site("cso", ["benefits_office"], programs=[prog("tanf", "delivers"), prog("basic_food", "delivers")])]
        places = rc.Places(services)
        p = persona(help_wanted="utilities;housing", LIFELINE_status="eligible_now", LIHEAP_status="likely_fit")
        top = {t["service_id"]: t["needs_met"] for t in rc.recommend(p, services, places)["top"]}
        self.assertEqual(top.get("liheap"), ["utilities"])     # energy help is not housing help
        self.assertNotIn("utilities", top.get("lifeline", []))  # a phone discount is not utility help
        r = rc.recommend(persona(help_wanted="time_off_work"), services, places)
        self.assertNotIn("pfml", [t["service_id"] for t in r["top"]])
        self.assertIn("paid_family_leave", [e["program"] for e in r["excluded"]])
        p = persona(help_wanted="food", BF_status="eligible_now")
        self.assertIn("cso", [t["service_id"] for t in rc.recommend(p, services, places)["top"]])
        p["current_benefits"] = "snap"                          # already on Basic Food: nothing to apply for here
        self.assertNotIn("cso", [t["service_id"] for t in rc.recommend(p, services, places)["top"]])

    def test_direct_site_beats_hotline_for_asked_need(self):
        hotline = make_record(id="hotline", name="hotline", service_tags=["resource_navigation", "statewide"],
                              programs=[prog("basic_food", "enrollment_help")], service_area=["statewide"],
                              phone="(800) 555-0102", modality=["phone"], cost="free", source_id="t", source_name="t",
                              source_publisher="t", source_url="https://example.org", retrieved_at="2026-12-04", license="x")
        services = self.services + [hotline]
        p = persona(help_wanted="food", BF_status="eligible_now")
        top = rc.recommend(p, services, rc.Places(services))["top"]
        ids = [t["service_id"] for t in top]
        self.assertEqual(ids[0], "food_near")
        self.assertEqual(top[0]["needs_met_directly"], ["food"])
        if "hotline" in ids:
            self.assertEqual(next(t for t in top if t["service_id"] == "hotline")["needs_met_directly"], [])
        # With no site that gives food directly, the hotline still fills the need.
        only = [s for s in self.services if not set(s["service_tags"]) & {"food_bank", "community_fridge"}] + [hotline]
        r = rc.recommend(p, only, rc.Places(only))
        self.assertIn("hotline", [t["service_id"] for t in r["top"]])
        self.assertNotIn("food", r["unmet_needs"])

    def test_school_clinics_and_mutual_aid_housing(self):
        sbhc = site("X Middle School Health Center", ["health_center", "primary_care"])
        sbhc2 = site("sbhc2", ["health_center"], attributes={"location_setting": "Co-located with School"})
        clinic = site("clinic", ["health_center", "primary_care"], lat=47.65, lon=-122.33)
        ma = site("ma", ["mutual_aid", "food_bank", "rent_utility_help"], cost="free")
        shelter = site("shelter", ["emergency_shelter"], lat=47.63, lon=-122.33)
        services = self.services + [sbhc, sbhc2, clinic, ma, shelter]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="child_health;food;housing", children_ages="0;8"), services, places)
        ids = [t["service_id"] for t in r["top"]]
        self.assertNotIn("X Middle School Health Center", ids)
        self.assertNotIn("sbhc2", ids)
        self.assertIn("clinic", ids)
        self.assertIn("shelter", ids)  # mutual aid rent help is indirect, so a shelter still gets the housing slot
        self.assertNotIn("housing", next((t["needs_met_directly"] for t in r["top"] if t["service_id"] == "ma"), []))

    def test_benchmark_v5_fixes(self):
        fs = site("fs", ["pregnant_postpartum_program", "parenting_support", "resource_navigation"],
                  programs=[prog("first_steps", "delivers")])
        efap = site("efap", ["food_bank", "resource_navigation"])
        prepares = site("prepares", ["parenting_support", "peer_support"],
                        eligibility_notes="Free support for parents from pregnancy to the child's 5th birthday.")
        clinic = site("clinic", ["health_center"])
        dup = site("clinic_fs", ["pregnant_postpartum_program"], programs=[prog("first_steps", "delivers")])
        dup["phone"] = clinic["phone"]
        services = self.services + [fs, efap, prepares, clinic, dup]
        places = rc.Places(services)
        p = persona(help_wanted="food;health_coverage;emotional_support", FS_status="eligible_now", pregnancy_status="pregnant")
        r = rc.recommend(p, services, places)
        top = {t["service_id"]: t["needs_met"] for t in r["top"]}
        for sid in ("fs", "efap"):
            self.assertNotIn("health_coverage", top.get(sid, []))  # support programs and food banks are not coverage help
        self.assertFalse({"clinic", "clinic_fs"} <= set(top))      # one place, two listings: shown once
        older = persona(help_wanted="emotional_support", pregnancy_status="pregnancy_ended_no_birth", children_ages="8;10")
        self.assertNotIn("prepares", [t["service_id"] for t in rc.recommend(older, services, places)["top"]])
        arc = site("arc", ["parenting_support", "peer_support"], populations_served=["parents of a child with a disability"])
        s2 = services + [arc]
        self.assertNotIn("arc", [t["service_id"] for t in rc.recommend(older, s2, rc.Places(s2))["top"]])
        older["child_special_health_needs"] = "yes"
        self.assertIn("arc", [t["service_id"] for t in rc.recommend(older, s2, rc.Places(s2))["top"]])
        young = persona(help_wanted="emotional_support", children_ages="2")
        self.assertIn("prepares", [t["service_id"] for t in rc.recommend(young, services, places)["top"]])

    def test_diapers_and_community_programs(self):
        wic = site("wic2", ["wic_clinic"], programs=[prog("wic", "delivers")])
        diapers = site("diapers", ["diaper_bank"], lat=47.62, lon=-122.33)
        doula = site("doula_llc", ["doula"])
        hv = site("home_visiting", ["parenting_support", "pregnant_postpartum_program"], lat=47.63, lon=-122.33, cost="free")
        services = self.services + [wic, diapers, doula, hv]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="baby_supplies;food", WIC_status="eligible_now", children_ages="0"), services, places)
        ids = [t["service_id"] for t in r["top"]]
        self.assertIn("diapers", ids)  # WIC gives formula, not diapers
        self.assertEqual(next(t for t in r["top"] if t["service_id"] == "wic2")["needs_met_directly"], ["food"])
        r = rc.recommend(persona(help_wanted="pregnancy_and_parenting_support", pregnancy_status="pregnant"), services, places)
        ids = [t["service_id"] for t in r["top"]]
        self.assertLess(ids.index("home_visiting"), ids.index("doula_llc") if "doula_llc" in ids else 99)

    def test_homeless_only_and_first_steps_insurance(self):
        boh = site("boh", ["diaper_bank"], eligibility_notes="Free diapers for families facing homelessness.")
        fs = site("fs2", ["pregnant_postpartum_program"], programs=[prog("first_steps", "delivers")])
        services = self.services + [boh, fs]
        places = rc.Places(services)
        ids = lambda p: [t["service_id"] for t in rc.recommend(p, services, places)["top"]]  # noqa: E731
        self.assertNotIn("boh", ids(persona(help_wanted="baby_supplies", housing_status="stable", children_ages="0")))
        self.assertIn("boh", ids(persona(help_wanted="baby_supplies", housing_status="shelter", children_ages="0")))
        p = persona(help_wanted="pregnancy_and_parenting_support", FS_status="eligible_now", pregnancy_status="pregnant")
        self.assertNotIn("fs2", ids(dict(p, insurance="private")))
        self.assertIn("fs2", ids(dict(p, insurance="medicaid")))

    def test_zip_service_area(self):
        # FWCCN serves "ZIP 98003 or 98023 (and parts of 98001 and 98422)": skip a person whose ZIP is elsewhere
        fw = site("fw", ["food_bank"], eligibility_notes="For ZIP 98003 or 98023 (and parts of 98001 and 98422), income at or below 50%.")
        self.assertEqual(rc.stated_restrictions(fw)["zips"], {"98003", "98023", "98001", "98422"})
        p = persona(help_wanted="food")
        self.assertEqual(rc.evaluate_site(fw, dict(p, zip="98032"), {}, {"food"}, set())[0], "skip")
        self.assertNotEqual(rc.evaluate_site(fw, dict(p, zip="98003"), {}, {"food"}, set())[0], "skip")
        self.assertNotEqual(rc.evaluate_site(fw, dict(p, zip=""), {}, {"food"}, set())[0], "skip")  # no ZIP never excludes

    def test_rent_help_not_for_utilities_only(self):
        ep = site("ep", ["rent_utility_help"], eligibility_notes="Past-due rent for renters facing eviction. Not for utilities only.")
        self.assertTrue(rc.stated_restrictions(ep)["no_utilities"])
        p = persona(help_wanted="utilities")
        self.assertEqual(rc.evaluate_site(ep, p, {}, {"utilities"}, set())[0], "skip")
        kind, info = rc.evaluate_site(ep, persona(help_wanted="money"), {}, {"money"}, set())
        self.assertEqual((kind, info["met"]), ("candidate", ["money"]))

    def test_stated_area_and_dental_only(self):
        king_only = site("king_only", ["diaper_bank"], lat=47.58, lon=-122.40, service_area=["King"])
        dental = site("Kids Dental Clinic", ["health_center", "primary_care"], lat=47.61, lon=-122.33, county="Kitsap", zip="98312")
        services = self.services + [king_only, dental]
        places = rc.Places(services)
        p = persona(help_wanted="baby_supplies;child_health", county="Kitsap", zip="98312", children_ages="0",
                    child_special_health_needs="yes")
        ids = [t["service_id"] for t in rc.recommend(p, services, places)["top"]]
        self.assertNotIn("king_only", ids)          # the source says it serves King County only
        self.assertNotIn("Kids Dental Clinic", ids)  # dental-only site does not meet child health

    def test_lgbtq_groups_only_when_asked(self):
        grp = site("qt_group", ["peer_support"], fit_tags=["lgbtq_affirming"],
                   eligibility_notes="Free online support group for LGBTQIA+ people who are expecting or parenting.")
        open_site = site("affirming_pantry", ["food_bank"], fit_tags=["lgbtq_affirming"],
                         populations_served=["all community members", "LGBTQ+ communities (focus)"])
        services = self.services + [grp, open_site]
        places = rc.Places(services)
        ids = lambda p: [t["service_id"] for t in rc.recommend(p, services, places)["top"]]  # noqa: E731
        self.assertNotIn("qt_group", ids(persona(help_wanted="emotional_support;food")))
        self.assertIn("qt_group", ids(persona(help_wanted="emotional_support;food", lgbtq_affirming="required")))
        self.assertIn("affirming_pantry", ids(persona(help_wanted="food")))  # affirming and open to all

    def test_community_only_group_needs_that_community(self):
        grp = site("black_moms_group", ["peer_support"], culturally_specific_for=["Black or African-American"],
                   attributes={"community_only": True})
        open_site = site("comm_pantry2", ["food_bank"], culturally_specific_for=["Ethiopian community"])
        services = self.services + [grp, open_site]
        places = rc.Places(services)
        ids = lambda p: [t["service_id"] for t in rc.recommend(p, services, places)["top"]]  # noqa: E731
        self.assertNotIn("black_moms_group", ids(persona(help_wanted="emotional_support")))
        self.assertIn("black_moms_group", ids(persona(help_wanted="emotional_support", community="black")))
        self.assertIn("comm_pantry2", ids(persona(help_wanted="food")))  # community-run but open to all

    def test_plan_only_benefit_is_never_direct(self):
        plan = site("plan_diapers", ["baby_supplies"], eligibility_notes="Only for people whose Apple Health plan is Wellpoint: free diapers.")
        services = self.services + [plan]
        places = rc.Places(services)
        top = rc.recommend(persona(help_wanted="baby_supplies"), services, places)["top"]
        hit = [t for t in top if t["service_id"] == "plan_diapers"]
        self.assertTrue(hit)
        self.assertEqual(hit[0]["needs_met_directly"], [])

    def test_only_when_group_needs_that_answer(self):
        grp = site("nicu_group", ["peer_support", "perinatal_mental_health"], attributes={"only_when": "nicu_baby"})
        services = self.services + [grp]
        places = rc.Places(services)
        ids = lambda p: [t["service_id"] for t in rc.recommend(p, services, places)["top"]]  # noqa: E731
        self.assertNotIn("nicu_group", ids(persona(help_wanted="emotional_support")))
        self.assertIn("nicu_group", ids(persona(help_wanted="emotional_support", nicu_baby="yes")))

    def test_community_preference(self):
        far_comm = site("comm_pantry", ["food_bank"], lat=47.66, lon=-122.33,
                        culturally_specific_for=["Ethiopian community"])
        dv_comm = site("dv_comm", ["domestic_violence"], attributes={"dshs_category": "Culturally and Community Specific"},
                       culturally_specific_for=["Latinx communities"])
        dv_open = site("dv_open", ["domestic_violence"], lat=47.70, lon=-122.33)
        services = self.services + [far_comm, dv_comm, dv_open]
        places = rc.Places(services)
        ids = lambda p: [t["service_id"] for t in rc.recommend(p, services, places)["top"]]  # noqa: E731
        self.assertNotEqual(ids(persona())[0], "comm_pantry")  # no answer: nothing changes
        self.assertEqual(ids(persona(community="ethiopian"))[0], "comm_pantry")  # chosen community moves it up
        self.assertNotEqual(ids(persona(community="african"))[0], "comm_pantry")  # broad group: no narrow match
        self.assertEqual(ids(persona(immigration_status="refugee_asylee"))[0], ids(persona())[0])  # never inferred
        self.assertEqual(ids(persona(community="latino"))[0], ids(persona())[0])  # another community: unchanged
        self.assertEqual(rc.person_communities({"community": "somali;made_up;deaf"}), {"somali", "african", "poc", "deaf"})
        self.assertEqual(rc.person_communities({"community": "declined"}), set())
        # Community-specific DV programs: only when the person chose that community.
        self.assertNotIn("dv_comm", ids(persona(help_wanted="safety")))
        self.assertIn("dv_comm", ids(persona(help_wanted="safety", community="latino")))
        self.assertEqual(rc.site_communities({"culturally_specific_for": ["mothers of color"]}), {"poc"})
        self.assertTrue(rc.site_communities({"culturally_specific_for": ["mothers of color"]})
                        & rc.person_communities({"community": "korean"}))  # Korean is a community of color

    def test_every_community_wording_is_mapped(self):
        out = Path(__file__).resolve().parent.parent / "out" / "services.json"
        if not out.exists():
            self.skipTest("no build output")
        words = {w for r in json.loads(out.read_text()) for w in r.get("culturally_specific_for") or []}
        self.assertEqual(sorted(words - set(rc.COMMUNITY_OF_SOURCE_TEXT)), [])

    def test_disability_preference(self):
        cil = site("cil", ["disability_services"], attributes={"disabilities_served": ["All Disabilities"], "disability_only": True})
        deaf = site("deaf_center", ["disability_services"], lat=47.64, attributes={"disabilities_served": ["D/deaf"]})
        p2p = site("p2p", ["parenting_support", "peer_support", "disability_services"], lat=47.62,
                   eligibility_notes="Free support for parents of children with disabilities or special health care needs.",
                   attributes={"disabilities_served": ["All Disabilities"], "serves_families": True})
        nami = site("nami", ["peer_support", "disability_services"], attributes={"disabilities_served": ["Mood Disorders"]})
        services = self.services + [cil, deaf, p2p, nami]
        places = rc.Places(services)
        rec = lambda p: rc.recommend(p, services, places)  # noqa: E731
        ids = lambda p: [t["service_id"] for t in rec(p)["top"]]  # noqa: E731
        # No answer: no disability need, CIL and Deaf center never shown, even to someone asking for support.
        self.assertNotIn("disability_support", rc.needs(persona())[1])
        for x in ("cil", "deaf_center"):
            self.assertNotIn(x, ids(persona(help_wanted="disability_support")))
        # Named a disability: the need is screened in and the matching site ranks first.
        p = persona(help_wanted="", disability="deaf")
        self.assertIn("disability_support", rc.needs(p)[1])
        top = rec(p)["top"]
        self.assertEqual(top[0]["service_id"], "deaf_center")
        self.assertIn("serves people with your disability", top[0]["why"])
        self.assertIn("cil", ids(p))
        self.assertNotIn("deaf_center", ids(persona(help_wanted="", disability="autistic")))  # another disability
        self.assertIn("deaf_center", ids(persona(help_wanted="", community="deaf")))  # the Deaf community answer counts
        # Parent to Parent: for parents of a child with a disability, not for a disabled parent.
        self.assertNotIn("p2p", ids(persona(help_wanted="", disability="autistic")))
        self.assertIn("p2p", ids(persona(help_wanted="", child_special_health_needs="yes")))
        # Mental health peer group: a depression/anxiety screen counts; otherwise only the person's own answer.
        self.assertNotIn("nami", ids(persona(help_wanted="emotional_support")))
        self.assertIn("nami", ids(persona(help_wanted="emotional_support", risk_factors="perinatal_mental_health")))
        self.assertIn("nami", ids(persona(help_wanted="emotional_support", disability="mental_health")))
        self.assertEqual(rc.person_disabilities({"disability": "declined;none;made_up"}), set())

    def test_contact_preference(self):
        phone = site("phone_pantry", ["food_bank"], lat=47.66, modality=["phone"])
        services = self.services + [phone]
        places = rc.Places(services)
        why = lambda p: {t["service_id"]: t["why"] for t in rc.recommend(p, services, places, top_n=10)["top"]}  # noqa: E731
        self.assertNotIn("the way you prefer", why(persona())["phone_pantry"])
        self.assertIn("can be reached the way you prefer (phone)", why(persona(contact_preference="call"))["phone_pantry"])
        self.assertNotIn("the way you prefer", why(persona(contact_preference="in_person"))["phone_pantry"])

    def test_regional_office_reachable_by_phone_is_not_too_far(self):
        # Same site 120 km away: a walk-in-only office is penalised; one that names the county and answers by phone is not.
        far = dict(lat=46.50, lon=-122.33, county="Lewis")
        walk = site("walk_far", ["food_bank"], service_area=["King"], **far)
        call = site("call_far", ["food_bank"], service_area=["King"], **{**far, "modality": ["in_person", "phone"]})
        services = self.services + [walk, call]
        ids = [t["service_id"] for t in rc.recommend(persona(), services, rc.Places(services), top_n=20)["top"]]
        self.assertLess(ids.index("call_far"), ids.index("walk_far"))

    def test_sign_language_user_reaches_deaf_center(self):
        deaf = site("deaf_center", ["disability_services"], languages=["ASL"],
                    attributes={"disabilities_served": ["D/deaf"], "disability_only": True})
        p = persona(language="Sign language", disability="", help_wanted="disability_support")
        self.assertNotEqual(rc.evaluate_site(deaf, p, {pid: rc.program_result(p, pid) for pid in rc.PREFIX}, *rc.needs(p))[0], "skip")
        q = persona(language="English", disability="", help_wanted="disability_support")
        self.assertEqual(rc.evaluate_site(deaf, q, {pid: rc.program_result(q, pid) for pid in rc.PREFIX}, *rc.needs(q))[0], "skip")

    def test_every_disability_wording_is_mapped(self):
        out = Path(__file__).resolve().parent.parent / "out" / "services.json"
        if not out.exists():
            self.skipTest("no build output")
        words = {w for r in json.loads(out.read_text()) for w in (r.get("attributes") or {}).get("disabilities_served") or []}
        self.assertTrue(words)
        self.assertEqual(sorted(words - set(DISABILITY_OF_SOURCE_TEXT)), [])

    def test_urgent_housing_first(self):
        shelter = site("shelter2", ["emergency_shelter"], lat=47.70, lon=-122.33)
        extra = [site(f"x{i}", [tag]) for i, tag in enumerate(["energy_assistance", "food_bank", "diaper_bank"])]
        extra[0]["programs"] = [prog("liheap", "delivers")]
        services = self.services + [shelter] + extra
        p = persona(help_wanted="utilities;food;baby_supplies;housing", housing_status="at_risk", LIHEAP_status="eligible_now",
                    children_ages="0")
        ids = [t["service_id"] for t in rc.recommend(p, services, rc.Places(services))["top"]]
        self.assertIn("shelter2", ids)  # at risk of losing housing: housing beats a third convenience need

    def test_treatment_only_with_substance_use(self):
        sud = site("sud", ["substance_use_treatment", "perinatal_mental_health"])
        services = self.services + [sud]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="emotional_support"), services, places)
        self.assertNotIn("sud", [t["service_id"] for t in r["top"]])
        r = rc.recommend(persona(help_wanted="emotional_support", risk_factors="substance_use"), services, places)
        self.assertIn("sud", [t["service_id"] for t in r["top"]])

    def test_city_fallback_location(self):
        s = make_record(id="nocoord", name="n", service_tags=["food_bank"], city="Seattle", county="King",
                        phone="(206) 555-0101", source_id="t", source_name="t", source_publisher="t",
                        source_url="https://example.org", retrieved_at="2026-12-04", license="x")
        loc, prec = self.places.of_site(s)
        self.assertEqual(prec, "city")

    def test_veteran_only_sites(self):
        v = site("vet", ["coordinated_entry"])
        v["name"] = "Additional Access Points for Veterans"
        services = self.services + [v]
        places = rc.Places(services)
        p = persona(help_wanted="housing", HOUSING_status="eligible_now")
        self.assertNotIn("vet", [t["service_id"] for t in rc.recommend(p, services, places)["top"]])
        p["veteran"] = "yes"
        self.assertIn("vet", [t["service_id"] for t in rc.recommend(p, services, places)["top"]])

    def test_stated_restrictions(self):
        def name_site(n):
            x = site("x", ["coordinated_entry"])
            x["name"] = n
            return rc.stated_restrictions(x)
        self.assertEqual(name_site("Additional Access Points for Young Adults (Non-Parenting): For those between 17.5 and 24 years old"),
                         {"age": (17.5, 24.0), "no_children": True})
        self.assertEqual(name_site("Northwest Youth Services - Youth & Young Adults 13-24"), {"age": (13.0, 24.0)})
        self.assertEqual(name_site("Community Youth Services - Youth & Young Adults to Age 24"), {"age": (0.0, 24.0)})
        self.assertEqual(name_site("VOA - Youth & Young Adult Singles and Families with or without Children"), {})
        self.assertEqual(name_site("Share and Care House - HEN Clients Only"), {"hen_only": True})
        self.assertEqual(name_site("Fatherhood Group / Grupo para Papás (Benton-Franklin Health District)"), {"dads_only": True})
        x = site("x", ["peer_support"]); x["name"] = "Mamás Unidas"; x["eligibility_notes"] = "Spanish-language support group for moms."
        self.assertEqual(rc.stated_restrictions(x), {"language_only": "Spanish"})
        y = site("young", ["coordinated_entry"])
        y["name"] = "Young Adults (Non-Parenting) between 17.5 and 24 years old"
        services = self.services + [y]
        p = persona(help_wanted="housing", HOUSING_status="eligible_now", age="22", pregnancy_status="pregnant")
        self.assertNotIn("young", [t["service_id"] for t in rc.recommend(p, services, rc.Places(services))["top"]])

    def test_culturally_specific_dv_not_auto_offered(self):
        dv = site("dv_cs", ["domestic_violence"])
        dv["attributes"] = {"dshs_category": "Culturally and Community Specific"}
        dv2 = site("dv_gen", ["domestic_violence"])
        services = self.services + [dv, dv2]
        p = persona(help_wanted="safety", pregnancy_status="pregnant")
        top = [t["service_id"] for t in rc.recommend(p, services, rc.Places(services))["top"]]
        self.assertNotIn("dv_cs", top)
        self.assertIn("dv_gen", top)

    def test_rent_help_not_housing_without_a_rental(self):
        # Benchmark AMB-25: no steady place to live. A far mutual aid group with rent help and a food bank should not
        # outrank a nearby food bank by claiming the housing need too.
        ma = site("ma_far", ["mutual_aid", "food_bank", "rent_utility_help"], lat=47.75, lon=-122.33, cost="free")
        caa = site("rent_only", ["rent_utility_help"], lat=47.61, lon=-122.33)
        services = self.services + [ma, caa]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="food;housing", housing_status="no_steady_place"), services, places)
        ids = [t["service_id"] for t in r["top"]]
        self.assertEqual(ids[0], "food_near")
        self.assertNotIn("rent_only", ids)
        for t in r["top"]:
            self.assertNotIn("housing", t["needs_met"])
        # Someone renting still gets rent help for housing.
        r2 = rc.recommend(persona(help_wanted="housing", housing_status="renting"), services, places)
        self.assertIn("rent_only", [t["service_id"] for t in r2["top"]])

    def test_home_problems_and_new_needs(self):
        # Kaiser screener home problems: a site meets home_repair_safety only if it fixes the problem named.
        wx = site("wx", ["weatherization"], lat=47.61, lon=-122.33)
        lead = site("lead", ["lead_hazard"], lat=47.61, lon=-122.33)
        bfet = site("bfet", ["bfet"], lat=47.61, lon=-122.33)
        evict = make_record(id="evict", name="evict", service_tags=["tenant_rights", "legal_aid"], service_area=["statewide"],
                            phone="(800) 555-0103", modality=["phone"], cost="free", source_id="t", source_name="t",
                            source_publisher="t", source_url="https://example.org", retrieved_at="2026-12-04", license="x")
        services = self.services + [wx, lead, bfet, evict]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="", home_problems="no_heat"), services, places)
        self.assertIn("home_repair_safety", r["needs_screened"])
        self.assertIn("utilities", r["needs_screened"])
        top = {t["service_id"]: t["needs_met"] for t in r["top"]}
        self.assertIn("home_repair_safety", top.get("wx", []))
        self.assertNotIn("lead", top)
        r = rc.recommend(persona(help_wanted="", home_problems="lead"), services, places)
        top = {t["service_id"]: t["needs_met"] for t in r["top"]}
        self.assertIn("home_repair_safety", top.get("lead", []))
        self.assertNotIn("home_repair_safety", top.get("wx", []))
        # A renter at risk of eviction is screened for legal help, met by tenant rights (never counted as housing).
        r = rc.recommend(persona(help_wanted="housing", housing_status="at_risk"), services, places)
        self.assertIn("legal_help", r["needs_screened"])
        ev = next((t for t in r["top"] if t["service_id"] == "evict"), None)
        self.assertIsNotNone(ev)
        self.assertEqual(ev["needs_met"], ["legal_help"])
        # BFET serves only people eligible for Basic Food, and only for jobs and school.
        r = rc.recommend(persona(help_wanted="employment;food", BF_status="eligible_now"), services, places)
        b = next((t for t in r["top"] if t["service_id"] == "bfet"), None)
        self.assertIsNotNone(b)
        self.assertEqual(b["needs_met"], ["employment"])
        r = rc.recommend(persona(help_wanted="employment", BF_status="not_eligible"), services, places)
        self.assertNotIn("bfet", [t["service_id"] for t in r["top"]])

    def test_round7_needs_and_local_only(self):
        # New needs are met only by their own tags; a car seat program does not count as diapers or baby supplies.
        rx = site("rx", ["medication_help", "statewide"], modality=["phone", "virtual"])
        seat = site("seat", ["car_seat"])
        alarm = site("alarm", ["smoke_alarm"], attributes={"local_only_km": 8})
        far_place = site("far_place", ["food_bank"], lat=47.20, lon=-121.99, zip="98022")  # Enumclaw, ~50 km away
        services = [rx, seat, alarm, far_place]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="medications;car_seat"), services, places)
        top = {t["service_id"]: t["needs_met"] for t in r["top"]}
        self.assertEqual(top.get("rx"), ["medications"])
        self.assertEqual(top.get("seat"), ["car_seat"])
        r = rc.recommend(persona(help_wanted="baby_supplies"), services, places)
        self.assertNotIn("seat", [t["service_id"] for t in r["top"]])
        # A fire district's alarm program is offered near the site, never to someone farther than its local_only_km.
        near = rc.recommend(persona(help_wanted="", home_problems="smoke_alarm"), services, places)
        self.assertIn("alarm", [t["service_id"] for t in near["top"]])
        far = rc.recommend(persona(help_wanted="", home_problems="smoke_alarm", zip="98022"), services, places)
        self.assertNotIn("alarm", [t["service_id"] for t in far["top"]])
        unknown = rc.recommend(persona(help_wanted="", home_problems="smoke_alarm", zip=""), services, places)
        self.assertNotIn("alarm", [t["service_id"] for t in unknown["top"]])  # county only: we can't tell the district

    def test_round8_needs_pcap_and_immigration(self):
        # Showers, diabetes classes and computers meet only their own needs; PCAP only with substance use.
        shower = site("shower", ["hygiene_center"])
        dm = site("dm", ["diabetes_education"])
        pc = site("pc", ["internet_device", "statewide"], modality=["phone", "virtual"])
        pcap = site("pcap", ["pregnant_postpartum_program", "pcap"])
        fam = site("fam", ["parenting_support"])
        imm = site("imm", ["legal_aid", "immigration_legal"])
        law = site("law", ["legal_aid"])
        services = [shower, dm, pc, pcap, fam, imm, law]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="hygiene;diabetes;phone_internet"), services, places)
        top = {t["service_id"]: t["needs_met"] for t in r["top"]}
        self.assertEqual(top, {"shower": ["hygiene"], "dm": ["diabetes"], "pc": ["phone_internet"]})
        r = rc.recommend(persona(help_wanted="pregnancy_and_parenting_support"), services, places)
        self.assertNotIn("pcap", [t["service_id"] for t in r["top"]])
        r = rc.recommend(persona(help_wanted="pregnancy_and_parenting_support", risk_factors="substance_use"), services, places)
        self.assertEqual(r["top"][0]["service_id"], "pcap")
        # An immigration lawyer first for a non-citizen; for a citizen it is one legal option among others.
        r = rc.recommend(persona(help_wanted="legal_help", immigration_status="undocumented"), services, places)
        self.assertEqual(r["top"][0]["service_id"], "imm")

    def test_food_benefit_gated_and_indirect(self):
        # SNAP Produce Match (food_benefit) is extra money at stores for Basic Food users: offered only when Basic Food
        # is not ruled out, and it never displaces a pantry that hands out food.
        pantry = site("pantry", ["food_bank"])
        pm = site("pm", ["food_benefit", "statewide"], modality=["in_person", "virtual"])
        services = [pantry, pm]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="food"), services, places)
        self.assertNotIn("pm", [t["service_id"] for t in r["top"]])
        self.assertIn("basic_food", [e["program"] for e in r["excluded"]])
        r = rc.recommend(persona(help_wanted="food", BF_status="eligible_now"), services, places)
        ids = [t["service_id"] for t in r["top"]]
        self.assertIn("pantry", ids)  # the pantry is not displaced
        self.assertIn("pm", ids)
        pm_top = [t for t in r["top"] if t["service_id"] == "pm"][0]
        self.assertEqual(pm_top["needs_met_directly"], [])
        self.assertEqual(pm_top["needs_met"], ["food"])

    def test_broad_community_does_not_push_out_own_language(self):
        # A site for "East African" people gets a smaller bonus for someone who chose Somali than a site in Somali gets
        # for language plus need; for someone who chose African it counts in full.
        ea = site("ea", ["resource_navigation"], culturally_specific_for=["East African Refugees and Immigrants"])
        so = site("so", ["resource_navigation"], languages=["Somali"], lat=47.62)
        services = [ea, so]
        places = rc.Places(services)
        r = rc.recommend(persona(help_wanted="health_coverage", language="Somali", community="somali"), services, places)
        self.assertEqual(r["top"][0]["service_id"], "so")
        r = rc.recommend(persona(help_wanted="health_coverage", community="african"), services, places)
        self.assertEqual(r["top"][0]["service_id"], "ea")

    def test_deterministic(self):
        a = rc.recommend(persona(), self.services, self.places)
        b = rc.recommend(persona(), list(self.services), rc.Places(self.services))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
