from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch12.decide import cheapest, conforms, cost, scores, sensitivity  # noqa: E402


class TestDecision(unittest.TestCase):
    def test_wrap_scores_highest(self) -> None:
        s = scores()
        self.assertEqual(max(s, key=s.get), "wrap")

    def test_the_winner_survives_changed_weights(self) -> None:
        self.assertGreater(sensitivity()["wrap"], 0.6)

    def test_the_cheapest_option_changes_with_volume(self) -> None:
        self.assertEqual(cheapest(50_000), "buy")
        self.assertEqual(cheapest(2_000_000), "build")

    def test_leaving_has_a_price(self) -> None:
        self.assertEqual(cost("buy", 50_000, leave=True) - cost("buy", 50_000), 2400)

    def test_an_adapter_must_keep_the_contract(self) -> None:
        self.assertTrue(conforms(lambda p, n: {"text": p, "tokens": 1}))
        self.assertFalse(conforms(lambda p, n: p))




from ch12.deeper import export_hours, rising, switching, uncertain  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_uncertain_scores_leave_the_choice_open(self) -> None:
        u = uncertain()
        self.assertLess(u["wrap"], 0.8)
        self.assertLess(u["buy"], 0.05)

    def test_a_rising_price_adds_up(self) -> None:
        self.assertEqual(rising("buy", 500_000, 0.0), 31_160)
        self.assertGreater(rising("buy", 500_000, 0.2), 36_000)

    def test_the_slow_export_is_the_api(self) -> None:
        h = export_hours(120, 20, 4_000_000, 2000)
        self.assertGreater(h["history through the API"], 10 * h["files"])

    def test_switching_cost_grows_with_tenants(self) -> None:
        self.assertEqual(switching(20)["evaluation calls"], 10 * switching(2)["evaluation calls"])
