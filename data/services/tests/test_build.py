"""Run: python3 -m unittest discover -s data/services/tests -v   (from the repo root)"""
from __future__ import annotations

import datetime as dt
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import build  # noqa: E402
from lib.common import norm_phone, norm_url, title_case  # noqa: E402
from lib.schema import make_record, prog  # noqa: E402
from lib.validate import find_possible_duplicates, validate  # noqa: E402

FIXTURES = HERE / "fixtures"
TODAY = dt.date(2026, 12, 5)


def rec(**kw):
    base = dict(id="t:1", name="Test", service_tags=["wic_clinic"], address="1 Main St", city="Olympia",
                zip="98501", county="Thurston", lat=47.0, lon=-122.9, phone="(360) 555-0100",
                source_id="t", source_name="Test data", source_publisher="Test agency", source_url="https://example.org", retrieved_at="2026-12-04", license="x")
    base.update(kw)
    return make_record(**base)


class TestHelpers(unittest.TestCase):
    def test_phone(self):
        self.assertEqual(norm_phone("509-534-9760"), "(509) 534-9760")
        self.assertEqual(norm_phone("1-800-923-7433"), "(800) 923-7433")
        self.assertEqual(norm_phone(5094604202), "(509) 460-4202")
        self.assertEqual(norm_phone("(509)578-5212 - 202"), "(509) 578-5212")
        self.assertIsNone(norm_phone("call us"))

    def test_url_and_case(self):
        self.assertIsNone(norm_url("https://"))
        self.assertEqual(norm_url("www.seamar.org"), "https://www.seamar.org")
        self.assertEqual(title_case("902 7TH ST STE 103"), "902 7th St Ste 103")
        self.assertEqual(title_case("Mixed Case Stays"), "Mixed Case Stays")
        self.assertEqual(title_case("KID'S PLACE CHILDREN'S CENTER"), "Kid's Place Children's Center")


class TestValidate(unittest.TestCase):
    def test_good_record_kept(self):
        kept, issues = validate([rec()], today=TODAY)
        self.assertEqual(len(kept), 1)
        self.assertFalse([i for i in issues if i["level"] == "error"])

    def test_wa_only(self):
        for bad in (rec(zip="97201"), rec(state="OR"), rec(lat=40.8, lon=-73.9)):
            kept, issues = validate([bad], today=TODAY)
            self.assertEqual(kept, [], issues)

    def test_vocab(self):
        kept, _ = validate([rec(service_tags=["made_up"])], today=TODAY)
        self.assertEqual(kept, [])
        kept, _ = validate([rec(programs=[prog("not_a_program", "delivers")])], today=TODAY)
        self.assertEqual(kept, [])

    def test_required_and_contact(self):
        kept, _ = validate([rec(source_url=None)], today=TODAY)
        self.assertEqual(kept, [])
        kept, _ = validate([rec(phone=None, address=None, url=None)], today=TODAY)
        self.assertEqual(kept, [])

    def test_duplicates(self):
        kept, issues = validate([rec(), rec()], today=TODAY)
        self.assertEqual(len(kept), 1)
        self.assertTrue(any(i["code"] == "duplicate_id" for i in issues))
        kept, issues = validate([rec(), rec(id="t:2")], today=TODAY)
        self.assertEqual(len(kept), 1)
        a, b = rec(id="a:1", source_id="a", address="1 Main Street"), rec(id="b:1", source_id="b", address="1 MAIN ST, Suite 4")
        self.assertEqual(len(find_possible_duplicates([a, b])), 1)

    def test_unknown_sector(self):
        kept, issues = validate([rec(sector="business")], today=TODAY)
        self.assertEqual(kept, [])
        self.assertIn("unknown_sector", {i["code"] for i in issues})

    def test_stale(self):
        _, issues = validate([rec(retrieved_at="2026-01-01", source_updated_at="2024-07-04")], today=TODAY)
        codes = {i["code"] for i in issues}
        self.assertIn("stale_fetch", codes)
        self.assertIn("stale_source", codes)


class TestFixtureBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        out = Path(cls.tmp.name)
        rc = build.main(["--raw-dir", str(FIXTURES), "--out-dir", str(out), "--no-sources-md",
                         "--referrals", str(FIXTURES / "referrals_synthetic.csv")])
        assert rc == 0
        cls.records = json.loads((out / "services.json").read_text())
        cls.report = json.loads((out / "build_report.json").read_text())
        cls.db = sqlite3.connect(out / "services.sqlite")

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.tmp.cleanup()

    def ids(self, source):
        return [r for r in self.records if r["source_id"] == source]

    def test_no_errors(self):
        self.assertEqual(self.report["errors"], [])

    def test_filters(self):
        self.assertEqual(len(self.ids("hrsa_health_centers")), 2)       # NY row dropped
        self.assertEqual(len(self.ids("samhsa_findtreatment")), 2)      # non-PW row dropped
        self.assertEqual(len(self.ids("headstart_locator")), 3)         # Closed dropped, Omak HS+EHS merged
        self.assertEqual(len(self.ids("nppes_perinatal")), 1)           # individual (NPI-1) dropped
        self.assertEqual(len(self.ids("hca_nemt_brokers")), 3)          # Mason N/S merged
        self.assertEqual(len(self.ids("planned_parenthood_wa")), 1)     # no-street entry dropped
        self.assertEqual(len(self.ids("seattle_food_committee")), 1)    # "coming soon" dropped

    def test_sector(self):
        pp = self.ids("planned_parenthood_wa")[0]
        self.assertEqual(pp["sector"], "nonprofit")
        self.assertEqual(set(pp["service_tags"]), {"family_planning", "pregnancy_testing"})
        sfc = self.ids("seattle_food_committee")[0]
        self.assertEqual((sfc["address"], sfc["zip"], sfc["phone"]), ("1522 14th Ave", "98122", "(206) 324-3664"))
        self.assertEqual(sfc["source_updated_at"], "2026-10-01")
        sectors = {r["sector"] for r in self.ids("curated")}
        # blank when the org's own pages do not say who runs it; government only for an agency's own page
        self.assertEqual(sectors - {None}, {"nonprofit", "mutual_aid", "government"})
        self.assertTrue(all(r["sector"] is None for r in self.ids("hrsa_health_centers")))
        fridges = [r for r in self.ids("curated") if "community_fridge" in r["service_tags"]]
        self.assertEqual(len(fridges), 9)  # round 19: 3 Whatcom Freedges
        self.assertIn("Peoples Breakfast (U District)", {r["name"] for r in self.ids("curated")})

    def test_headstart_types_merged(self):
        omak = [r for r in self.ids("headstart_locator") if r["name"] == "Omak"]
        self.assertEqual(len(omak), 1)
        r = omak[0]
        self.assertEqual(set(r["service_tags"]), {"head_start", "early_head_start"})
        self.assertEqual([p["program_id"] for p in r["programs"]], ["early_head_start"])
        self.assertEqual(r["attributes"]["slots"], 46)

    def test_no_private_child_care(self):
        """Team decision 2026-12-05: private licensed child care centers are not listed."""
        self.assertEqual(self.ids("dcyf_child_care"), [])
        tags = {t for r in self.records for t in r["service_tags"]}
        self.assertFalse(tags & {"child_care_center", "infant_care"})

    def test_program_links(self):
        progs = {p["program_id"] for r in self.records for p in r["programs"]}
        for pid in ("basic_food", "wic", "early_head_start", "apple_health_rides", "housing_coordinated_entry",
                    "perinatal_support_wa", "apple_health_pregnancy"):
            self.assertIn(pid, progs)

    def test_no_personal_fields(self):
        # Organization mailboxes (round 24) are the one place an address may appear; check them, then leave them out.
        from lib.common import is_org_mailbox
        recs = json.loads(json.dumps(self.records))
        for r in recs:
            if r.get("email"):
                self.assertTrue(is_org_mailbox(r["email"]), r["email"])
            r.pop("email", None)
            (r.get("evidence") or {}).pop("email", None)
        blob = json.dumps(recs).lower()
        for needle in ("primarycontact", "licensor", "@", "authorized_official"):
            self.assertNotIn(needle, blob)

    def test_review_links_only(self):
        for r in self.records:
            self.assertEqual(set(r["review_links"]), {"google_maps", "yelp", "reddit"})
            self.assertTrue(all(u.startswith("https://") for u in r["review_links"].values()))
            if r["id"] != self.FEEDBACK_ID:
                self.assertIsNone(r["community_feedback"])

    FEEDBACK_ID = "seattle_food_committee:dbc0f0048544"  # FAME fixture row

    def test_referrals_feed_community_feedback(self):
        r = next(r for r in self.records if r["id"] == self.FEEDBACK_ID)
        self.assertEqual(r["community_feedback"], "2026-12-01 navigator: Short line on Tuesdays. (synthetic)")
        self.assertEqual(self.report["referrals"]["rows"], 2)
        self.assertEqual(len(self.report["referrals"]["problems"]), 1)   # real-looking person_id rejected
        n, = self.db.execute("SELECT referrals FROM service_referral_stats WHERE service_id = ?", (r["id"],)).fetchone()
        self.assertEqual(n, 2)

    def test_access_fields(self):
        hrsa = self.ids("hrsa_health_centers")[0]
        self.assertEqual((hrsa["cost"], hrsa["modality"]), ("sliding_scale", ["in_person"]))
        self.assertIn("chapter9", hrsa["access_basis"])
        self.assertTrue(all(r["cost"] == "free" for r in self.ids("headstart_locator")))
        self.assertTrue(all(r["modality"] == ["phone"] for r in self.ids("hca_nemt_brokers")))
        gay_city = next(r for r in self.ids("curated") if r["name"].startswith("Gay City"))
        self.assertEqual((gay_city["fit_tags"], gay_city["access_mode"]), (["lgbtq_affirming"], "walk_in"))
        # waitlist_status is only set where an agency's own page states it (LIHEAP rows, hand-checked curated rows)
        self.assertTrue(all(not r["transit_access"] and not r["waitlist_status"] for r in self.records
                            if r["source_id"] not in ("commerce_liheap", "curated")))
        self.assertTrue(all(r["waitlist_status"] in (None, "", "open", "waitlist", "closed") for r in self.ids("curated")))

    def test_first_steps_and_dcyf_lists(self):
        mss = {r["county"]: r for r in self.ids("hca_first_steps_mss")}
        self.assertEqual(set(mss), {"Adams", "Kitsap", "Whatcom"})
        self.assertEqual(mss["Adams"]["modality"], ["in_person", "home_visit", "virtual"])
        self.assertIn("pregnant_postpartum_program", mss["Adams"]["service_tags"])
        self.assertIsNone(mss["Kitsap"]["address"])
        self.assertEqual(mss["Kitsap"]["modality"], ["home_visit"])
        self.assertEqual((mss["Whatcom"]["city"], mss["Whatcom"]["zip"]), ("Bellingham", "98225"))
        self.assertNotIn("pregnant_postpartum_program", mss["Whatcom"]["service_tags"])  # ICM only
        self.assertTrue(all(r["accepts_apple_health"] == "yes" for r in mss.values()))
        sf = self.ids("dcyf_strengthening_families")
        self.assertGreater(len(sf), 50)
        tribal_govts = ("Cowlitz Indian Tribe", "Lummi", "Suquamish", "Tulalip", "Nisqually")  # tribal: from a state list, not the tribe's own page
        self.assertFalse(any(t in (r["org"] or "") for r in sf for t in tribal_govts))
        nfp = [r for r in sf if r["attributes"]["model"] == "NFP"]
        self.assertTrue(all({"program_id": "nurse_family_partnership", "relation": "delivers"} in r["programs"]
                            for r in nfp))

    def test_aoc_csap(self):
        sa = {r["name"]: r for r in self.ids("aoc_csap")}
        self.assertFalse([n for n in sa if "Tribe" in n or n == "Lummi Nation" or "Oasis" in n])
        rr = sa["Rural Resources Victim Services"]
        self.assertEqual((rr["service_area"], rr["phone"]), (["Ferry", "Lincoln", "Stevens"], "(509) 684-6139"))
        self.assertTrue(all(r["address"] is None and r["service_tags"] == ["sexual_assault"] for r in sa.values()))

    def test_dshs_dv_programs(self):
        dv = self.ids("dshs_dv_programs")
        names = {r["name"] for r in dv}
        self.assertNotIn("Samish Social Services", names)  # tribal, from a third-party list: left out
        self.assertNotIn("Lummi Victims of Crime", names)
        self.assertTrue(all(r["address"] is None and r["service_tags"] == ["domestic_violence"] for r in dv))
        lw = next(r for r in dv if r["name"] == "LifeWire")
        self.assertEqual((lw["phone"], lw["city"], lw["attributes"]["office_phone"]), ("(425) 746-1940", "Bellevue", "(425) 562-8840"))
        mother_africa = next(r for r in dv if r["name"] == "Mother Africa")
        self.assertEqual(mother_africa["attributes"]["dshs_category"], "Culturally and Community Specific")

    def test_cms_rhc(self):
        rhc = {r["city"]: r for r in self.ids("cms_rhc")}
        self.assertEqual((rhc["Dayton"]["county"], rhc["Dayton"]["service_tags"]), ("Columbia", ["primary_care"]))
        # Pomeroy's ZIP is 89% Garfield (Columbia 9.7%): under the 90% rule the county is not set; the area keeps
        # each county with at least 10% of the ZIP's land.
        self.assertIsNone(rhc["Pomeroy"]["county"])
        self.assertEqual(rhc["Pomeroy"]["service_area"], ["Garfield"])
        self.assertEqual(rhc["Sunnyside"]["service_area"], ["Benton", "Yakima"])

    def test_wscap_caa(self):
        caa = {r["name"]: r for r in self.ids("wscap_caa")}
        self.assertNotIn("Seattle Conservation Corps (City of Seattle)", caa)
        bf = caa["Benton-Franklin Community Action Connections (BFCAC)"]
        self.assertEqual((bf["phone"], bf["service_area"], bf["county"]), ("(509) 545-4042", ["Benton", "Franklin"], None))
        self.assertEqual(caa["Hopelink"]["service_area"], ["King"])
        asotin = caa["Community Action Partnership (serving Asotin County)"]
        self.assertIsNone(asotin["county"])
        self.assertIn("Idaho", asotin["eligibility_notes"])

    def test_efap_leads(self):
        efap = {r["name"]: r for r in self.ids("wsda_efap_leads")}
        bmac = efap["Blue Mountain Action Council"]
        self.assertEqual(bmac["service_area"], ["Asotin", "Columbia", "Garfield", "Walla Walla"])
        self.assertEqual((bmac["phone"], bmac["url"]), ("(509) 529-4980", "https://www.bmacww.org"))
        skagit = efap["Skagit County Community Action Agency"]
        self.assertEqual(skagit["org"], "Community Action of Skagit County")
        self.assertIsNone(skagit["address"])  # PO Box is not a site address
        self.assertEqual(efap["South King County Food Coalition"]["service_area"], ["King"])

    def test_gap_sources(self):
        liheap = self.ids("commerce_liheap")
        covered = {c for r in liheap for c in r["service_area"]}
        self.assertEqual(len(covered), 39)                       # every WA county has an energy assistance agency
        self.assertTrue(all(r["phone"] and r["programs"] == [prog("liheap", "delivers")] for r in liheap))
        self.assertTrue(all(r["waitlist_status"] in (None, "closed") for r in liheap))
        clark = next(r for r in liheap if r["service_area"] == ["Clark"])
        self.assertEqual(clark["phone"], "(855) 353-4328")
        cso = self.ids("dshs_cso")
        self.assertEqual(len(cso), 51)
        self.assertTrue(all(r["hours"] and r["lat"] and r["county"] for r in cso))   # county filled from ZIP
        self.assertFalse(any("Tribe" in r["name"] or "Tribal" in r["name"] for r in cso))
        lines = {r["name"]: r for r in self.ids("statewide_lines")}
        pfml = lines["Paid Family and Medical Leave customer care"]
        self.assertEqual((pfml["phone"], pfml["service_area"]), ("(833) 717-2273", ["statewide"]))
        self.assertIn("lifeline", [p["program_id"] for p in lines["Lifeline Support Center (phone and internet discount)"]["programs"]])

    def test_county_view_includes_statewide(self):
        names = {n for (n,) in self.db.execute(
            "SELECT name FROM services_for_county WHERE for_county = 'Chelan'")}
        self.assertIn("Perinatal Support Washington Warm Line", names)
        self.assertIn("SAGE Family Advocacy Center", names)


if __name__ == "__main__":
    unittest.main()


class TestAuditOverrides(unittest.TestCase):
    """Rounds 24-25: fixes from the audit are applied at build time from curated/audit_overrides.csv."""

    def rec(self, rid, **kw):
        r = {"id": rid, "name": rid, "address": "1 Main St", "lat": 1.0, "lon": 2.0, "phone": "(206) 555-0100",
             "url": "https://state.example/list", "attributes": {}, "programs": [], "evidence": {}}
        for f in ("service_tags", "languages", "modality", "fit_tags", "culturally_specific_for", "populations_served",
                  "service_area"):
            r[f] = []
        r.update(kw)
        return r

    def test_actions(self):
        from lib import audit
        recs = [self.rec("a"), self.rec("b", service_tags=["wic"]), self.rec("c"), self.rec("d"), self.rec("e")]
        rep = audit.apply(recs, [
            {"id": "a", "action": "remove", "into": "", "reason": "closed", "checked_on": "2026-12-06"},
            {"id": "b", "action": "merge", "into": "c", "reason": "same site", "checked_on": "2026-12-06"},
            {"id": "d", "action": "set_url", "into": "https://org.example/locations/d", "reason": "own page",
             "checked_on": "2026-12-06"},
            {"id": "e", "action": "blank_address", "into": "", "reason": "looks like a home", "checked_on": "2026-12-06"},
            {"id": "zz", "action": "remove", "into": "", "reason": "gone", "checked_on": "2026-12-06"}])
        by = {r["id"]: r for r in recs}
        self.assertEqual(sorted(by), ["c", "d", "e"])
        self.assertEqual(by["c"]["service_tags"], ["wic"])
        self.assertEqual(by["d"]["url"], "https://org.example/locations/d")
        self.assertEqual(by["d"]["attributes"]["own_page_checked"], "2026-12-06")
        self.assertIsNone(by["e"]["address"])
        self.assertEqual(rep["missing"], ["zz"])

    def test_set_address_with_town(self):
        from lib import audit
        recs = [self.rec("a", city="Suquamish", zip="98392")]
        audit.apply(recs, [{"id": "a", "action": "set_address", "into": "19950 Seventh Ave NE | Poulsbo | 98370",
                            "reason": "own page", "checked_on": "2026-12-06"}])
        r = recs[0]
        self.assertEqual((r["address"], r["city"], r["zip"], r["lat"], r["lon"]),
                         ("19950 Seventh Ave NE", "Poulsbo", "98370", None, None))


    def test_set_org_and_withhold(self):
        from lib import audit
        recs = [self.rec("a", org="Jane Doe", name="Sunny Days Early Learning Center")]
        rep = audit.apply(recs, [
            {"id": "a", "action": "set_org", "into": "Sunny Days Early Learning Center", "reason": "person's name",
             "checked_on": "2026-12-06"},
            {"id": "a", "action": "blank_address", "into": "", "reason": "licensee", "checked_on": "2026-12-06"}])
        r = recs[0]
        self.assertEqual(r["org"], "Sunny Days Early Learning Center")
        self.assertIsNone(r["address"])
        self.assertEqual(rep["org_renamed"], ["a"])

    def test_clear_url(self):
        from lib import audit
        recs = [self.rec("a")]
        recs[0]["url"] = "https://lapsed.example.org/"
        rep = audit.apply(recs, [{"id": "a", "action": "clear_url", "into": "", "reason": "domain redirects away",
                                  "checked_on": "2026-12-06"}])
        self.assertIsNone(recs[0]["url"])
        self.assertEqual(recs[0]["attributes"]["url_cleared"], "domain redirects away")
        self.assertEqual(rep["url_cleared"], ["a"])


class TestOrgEmail(unittest.TestCase):
    """Round 24: an optional org mailbox; a person's address is never stored."""

    def test_mailbox_rule(self):
        from lib.common import is_org_mailbox
        for ok in ("info@lffc.us", "intake@example.org", "vita@pimsavvy.com", "WIC@clinic.org"):
            self.assertTrue(is_org_mailbox(ok), ok)
        for bad in ("lbfiticcfs@gmail.com", "jane.doe@example.org", "jsmith@county.gov", "not-an-email", ""):
            self.assertFalse(is_org_mailbox(bad), bad)

    def test_evidence_refuses_personal_email(self):
        from lib import evidence as E
        rec = make_record(id="x:1", name="A", service_tags=["food_bank"], url="https://example.org/", source_id="x",
                          source_name="x", source_publisher="x", source_url="https://example.org/", retrieved_at="2026",
                          license="x")
        base = {"field": "email", "url": "https://example.org/contact", "confidence": "high", "service_id": "x:1",
                "check": {"quote_found": True, "robots_ok": True}}
        self.assertEqual(E.problems({**base, "value": "info@example.org", "quote": "Email info@example.org"}, rec), [])
        self.assertTrue(E.problems({**base, "value": "jane.doe@example.org", "quote": "jane.doe@example.org"}, rec))
        self.assertTrue(E.problems({**base, "value": "info@example.org", "quote": "Email us"}, rec))

    def test_validate_flags_personal_email(self):
        rec = make_record(id="x:1", name="A", service_tags=["food_bank"], url="https://example.org/", source_id="x",
                          source_name="x", source_publisher="x", source_url="https://example.org/", retrieved_at="2026",
                          license="x", email="jane.doe@example.org", county="King")
        issues = validate([rec])
        self.assertIn("personal_email", json.dumps(issues, default=str))
