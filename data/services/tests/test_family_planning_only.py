"""Apple Health Family Planning Only rule (engine_v3.family_planning_only, WAC 182-532-510)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "evals" / "persona_experiment" / "v3"))
import engine_v3 as E  # noqa: E402

BASE = dict(adults_in_household="1", children_ages="0", household_income_monthly="3000", insurance="none",
            immigration_status="undocumented")


def fpo(**kw):
    return next(r for r in E.evaluate(dict(BASE, **kw)) if r["program"] == "family_planning_only")


class FamilyPlanningOnly(unittest.TestCase):
    def test_not_while_pregnant(self):
        self.assertEqual(fpo(pregnancy_status="pregnant", due_date="2027-03-01")["status"], "not_eligible")

    def test_after_postpartum_coverage(self):
        r = fpo(pregnancy_status="postpartum", birth_date="2026-08-01", insurance="medicaid")
        self.assertEqual((r["status"], r["starts"]), ("eligible_later", "2027-09-01"))

    def test_uninsured_any_immigration_status(self):
        self.assertEqual(fpo(pregnancy_status="postpartum", birth_date="2025-06-01")["status"], "eligible_now")

    def test_income_line_260(self):
        self.assertEqual(fpo(pregnancy_status="postpartum", birth_date="2025-06-01",
                             household_income_monthly="4782")["status"], "not_eligible")   # 2 people: $4,781

    def test_insured_confidential_26_or_younger(self):
        self.assertEqual(fpo(pregnancy_status="not_pregnant", insurance="private", age="24")["status"], "eligible_now")
        self.assertEqual(fpo(pregnancy_status="not_pregnant", insurance="private", age="33")["status"], "needs_review")

    def test_already_on_apple_health(self):
        self.assertEqual(fpo(pregnancy_status="not_pregnant", insurance="medicaid")["status"], "not_eligible")


if __name__ == "__main__":
    unittest.main()
