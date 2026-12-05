"""Key-question nudges and the visit summary. python3 -m unittest discover web/demo/tests  (no network, no LLM)"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract as X  # noqa: E402
import nudges as N  # noqa: E402
import pipeline as P  # noqa: E402
import summary as S  # noqa: E402

TX = ("C: How is work going?\n"
      "P: I work at a cafe. I make about 1,500 a month. We get WIC already.\n"
      "C: Where are you staying?\n"
      "P: With my sister. The bus is hard with a stroller.")
FULL = {"help_wanted": "food", "current_benefits": "wic", "housing_status": "doubled_up", "hvs_worried_food": "never",
        "hvs_food_ran_out": "never", "transport": "public_transit", "employment": "part_time",
        "household_income_monthly": "1500"}
PLAN = {"programs": [{"missing": ["income"]}, {"missing": ["income", "employment"]}, {"missing": []}],
        "follow_ups": [{"date": "2026-12-20", "kind": "program"}, {"date": "2026-12-12", "kind": "program"},
                       {"date": "2026-12-10", "kind": "referral"}]}


def keys(fields, plan=PLAN):
    return [g["key"] for g in N.gaps(fields, TX, plan)]


class Nudges(unittest.TestCase):
    def test_no_nudge_when_all_key_fields_answered(self):
        self.assertEqual(keys(FULL), [])

    def test_nudge_appears_when_key_field_is_empty(self):
        for k in N.KEY_QUESTIONS:
            for f in k["fields"]:
                self.assertIn(k["key"], keys({**FULL, f: ""}), f)
                self.assertIn(k["key"], keys({x: v for x, v in FULL.items() if x != f}), f)  # missing key too

    def test_declined_never_triggers_a_nudge(self):
        for f in N.KEY_FIELDS:
            self.assertEqual(keys({**FULL, f: "declined"}), [], f)
        self.assertEqual(keys({f: "declined" for f in N.KEY_FIELDS}), [])

    def test_order_is_fixed(self):
        self.assertEqual(keys({}), ["priorities", "current_help", "social_needs", "job", "income"])

    def test_program_count_comes_from_plan_missing(self):
        g = {x["key"]: x for x in N.gaps({**FULL, "household_income_monthly": "", "employment": ""}, TX, PLAN)}
        self.assertEqual(g["income"]["programs"], 2)   # 'income' is mapped to household_income_monthly by the engine
        self.assertEqual(g["job"]["programs"], 1)
        g = N.gaps({**FULL, "household_income_monthly": ""}, TX, {"programs": []})
        self.assertEqual(g[0]["programs"], 0)          # the UI hides the count when it's 0

    def test_group_lists_only_the_empty_parts(self):
        g = N.gaps({**FULL, "hvs_worried_food": "", "transport": ""}, TX, PLAN)[0]
        self.assertEqual(g["fields"], ["hvs_worried_food", "transport"])
        self.assertEqual(g["parts"], ["worry about food", "rides"])

    def test_quote_is_a_whole_matching_sentence_or_none(self):
        g = {x["key"]: x for x in N.gaps({}, TX, PLAN)}
        self.assertEqual(g["income"]["quote"], "I make about 1,500 a month.")
        self.assertEqual(g["current_help"]["quote"], "We get WIC already.")
        self.assertEqual(g["job"]["quote"], "I work at a cafe.")   # client lines before the clinician's question
        self.assertIsNone(N.find_quote(TX, ["daycare"]))

    def test_ask_later_becomes_a_task_on_first_engine_follow_up(self):
        t = N.follow_up_tasks(PLAN, ["income", "nope"], "2026-12-05")
        self.assertEqual(t, [{"date": "2026-12-12", "what": "Ask: " + N.KEY_QUESTIONS[4]["question"], "kind": "ask"}])
        self.assertEqual(N.follow_up_tasks({"follow_ups": []}, ["job"], "2026-12-05")[0]["date"], "2026-12-12")
        t = N.follow_up_tasks(PLAN, ["social_needs"], "2026-12-05", {**FULL, "transport": ""})
        self.assertEqual(t[0]["what"], "Ask: How do you get to your visits?")   # a group asks only its empty parts


class Summary(unittest.TestCase):
    def test_only_confirmed_values(self):
        s = S.build({"employment": {"value": "part_time", "quote": "I work at a cafe.", "ok": True},
                     "household_income_monthly": {"value": "1500", "quote": None, "ok": False}}, TX)
        work = next(x for x in s["sections"] if x["id"] == "work")
        self.assertEqual([ln["text"] for ln in work["lines"]], ["Work or school: Part time"])
        self.assertEqual(s["footer"]["to_confirm"], 1)
        self.assertEqual(s["footer"]["quoted"], 1)
        self.assertIn("- Work or school: Part time", s["text"])

    def test_declined_reads_prefers_not_to_say_and_counts_as_covered(self):
        s = S.build({"household_income_monthly": {"value": "declined", "ok": True}}, TX)
        work = next(x for x in s["sections"] if x["id"] == "work")
        self.assertEqual(work["lines"][0]["text"], "Household income, $/month before tax (all sources): Prefers not to say")
        not_cov = [ln["key"] for ln in s["sections"][-1]["lines"]]
        self.assertNotIn("income", not_cov)
        self.assertEqual(s["footer"]["key_covered"], 1)

    def test_paraphrased_quote_is_dropped(self):
        s = S.build({"employment": {"value": "part_time", "quote": "I work in a coffee shop.", "ok": True}}, TX)
        self.assertIsNone(next(x for x in s["sections"] if x["id"] == "work")["lines"][0]["quote"])


class AllSamples(unittest.TestCase):
    def test_every_displayed_quote_is_an_exact_substring(self):
        """Nudge quotes and summary quotes, for all 27 synthetic visits."""
        seen = 0
        for s in X.SAMPLES:
            ex = X.extract(s["transcript"], s["visit_date"])["fields"]
            values = {k: v["value"] for k, v in ex.items()}
            plan = P.run(values, s["visit_date"])
            for g in N.gaps(values, s["transcript"], plan):
                if g["quote"] is not None:
                    seen += 1
                    self.assertIn(g["quote"], s["transcript"], f"{s['id']} {g['key']}")
            sm = S.build({k: {**v, "ok": True} for k, v in ex.items()}, s["transcript"])
            for sec in sm["sections"]:
                for ln in sec["lines"]:
                    if ln["quote"] is not None:
                        self.assertIn(ln["quote"], s["transcript"], f"{s['id']} {ln['field']}")
        self.assertGreater(seen, 10)

    def test_declining_every_gap_clears_the_card(self):
        for s in X.SAMPLES:
            values = {k: v["value"] for k, v in X.extract(s["transcript"], s["visit_date"])["fields"].items()}
            for g in N.gaps(values, s["transcript"], P.run(values, s["visit_date"])):
                for f in g["fields"]:
                    values[f] = "declined"
            plan = P.run(values, s["visit_date"])  # the engine accepts 'declined' in every key field
            self.assertEqual(N.gaps(values, s["transcript"], plan), [], s["id"])
            self.assertEqual(len(plan["programs"]), 19)


if __name__ == "__main__":
    unittest.main()
