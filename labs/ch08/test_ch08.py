from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch08.safety import decide, miss_rate, overall, unsupported  # noqa: E402


class TestSafety(unittest.TestCase):
    def test_the_average_hides_the_dust(self) -> None:
        self.assertGreater(miss_rate("dust", False), 4 * overall(False))

    def test_a_second_sensor_cuts_misses_by_an_order_of_magnitude(self) -> None:
        self.assertLess(overall(True), overall(False) / 10)

    def test_a_blind_camera_never_says_clear(self) -> None:
        self.assertEqual(decide(False, False, False), "walking pace")
        self.assertEqual(decide(False, False, True), "stop")

    def test_a_seen_person_stops_the_truck(self) -> None:
        self.assertEqual(decide(True, True, False), "stop")

    def test_the_independence_claim_has_no_evidence(self) -> None:
        self.assertEqual(unsupported(), ["Failures of camera and tag are independent"])




from ch08.deeper import alarms, frozen, stopping_distance, trials_needed, upper_bound  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_distance_grows_with_speed_and_latency(self) -> None:
        self.assertGreater(stopping_distance(10, 1.0), stopping_distance(10, 0.2) + 2)

    def test_raising_the_threshold_trades_false_alarms_for_misses(self) -> None:
        low, high = alarms(0.4), alarms(0.7)
        self.assertGreater(low["false alarms per shift"], high["false alarms per shift"])
        self.assertLess(low["people missed"], high["people missed"])

    def test_a_short_trial_proves_little(self) -> None:
        self.assertAlmostEqual(upper_bound(100), 0.0295, places=3)
        self.assertEqual(trials_needed(0.01), 299)

    def test_a_repeating_frame_is_unhealthy(self) -> None:
        self.assertTrue(frozen([(0.0, "a"), (0.05, "a"), (0.1, "a")], 0.12))
        self.assertFalse(frozen([(0.0, "a"), (0.05, "b"), (0.1, "c")], 0.12))
