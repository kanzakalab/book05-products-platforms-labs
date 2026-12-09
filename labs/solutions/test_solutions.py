from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from solutions.s03_reversing import run  # noqa: E402
from solutions.s05_receiver import crash_then_resume  # noqa: E402
from solutions.s08_correlated import dust  # noqa: E402
from solutions.s12_crossover import crossover  # noqa: E402


class TestSolutions(unittest.TestCase):
    def test_reversal_cancels_once_and_deletes_nothing(self) -> None:
        self.assertEqual(run(), {"rows": 4, "billable questions": 2})

    def test_only_the_receiver_prevents_the_second_payment(self) -> None:
        self.assertEqual((crash_then_resume(False), crash_then_resume(True)), (2, 1))

    def test_correlation_costs_four_times(self) -> None:
        self.assertEqual((dust(0.05), dust(0.2)), (0.01, 0.04))

    def test_the_exit_cost_moves_the_crossover(self) -> None:
        self.assertEqual((crossover(False), crossover(True)), (60000, 10000))




from solutions import (s00_split, s01_second_step, s02_idle_share, s02_roles, s03_plan_versions,  # noqa: E402
                       s03_questions, s03_sqlite, s04_bucket, s04_language, s05_cap, s06_acknowledge,
                       s07_duplicate, s07_persist, s08_stale, s09_freshness, s10_data_owner, s11_concurrent,
                       s11_suspend, s12_adapters, s13_nodi)


class TestMore(unittest.TestCase):
    def test_architecture_and_tenancy(self) -> None:
        self.assertEqual(s00_split.run()["exact"], s00_split.run()["invoice"])
        self.assertEqual(s01_second_step.run()["headroom after"], 0.47)
        self.assertEqual(s02_idle_share.run()["ledgerline idle"]["ledgerline"], 0)
        self.assertEqual(s02_roles.probe()["store manager"], ["general"])

    def test_money(self) -> None:
        self.assertEqual((s03_questions.run()["questions"], s03_questions.run()["calls"]), (1, 3))
        self.assertEqual((s03_plan_versions.rate(2, 12_000), s03_plan_versions.rate(5, 12_000)), (1_860_000, 2_400_000))
        self.assertEqual(s03_sqlite.run(), {"deliveries": 400, "rows": 200, "refused": 200})

    def test_gateway_and_experiences(self) -> None:
        self.assertEqual(s04_language.run(), {"bangla": "secondary", "banglish": "handoff"})
        self.assertLess(s04_bucket.run(), 42_000)
        self.assertGreater(s05_cap.run()[3]["handed off"], s05_cap.run()[20]["handed off"])
        self.assertGreater(s06_acknowledge.run(), 0.2)
        self.assertEqual(s07_duplicate.run()[1:], ["accepted", "refused: INV-00201 already has a refund request"])
        self.assertEqual(s07_persist.run(), {"after restart": 3, "after one acknowledgement": 2})

    def test_platform(self) -> None:
        self.assertEqual(len(s08_stale.failing(30)), 2)
        self.assertEqual(s09_freshness.run(), ["row-1"])
        self.assertEqual(s10_data_owner.run(), ["no data-owner approval for orders"])
        self.assertEqual(s11_suspend.run(), ["active", "suspended at leakage suite: 2 leaks"])
        self.assertEqual(s11_concurrent.run(), {"actions": 6, "distinct": 6, "status": "active"})
        self.assertEqual(s12_adapters.run(), {"by_words": True, "fixed_reply": True, "overrun": False})
        self.assertEqual(s13_nodi.lacking(["ledgerline", "meghdut", "nodi"]), {"nodi": ["handoff_queue"]})
