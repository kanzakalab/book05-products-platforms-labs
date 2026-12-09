from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch05.scale import load_test, restart_test  # noqa: E402


class TestLoad(unittest.TestCase):
    def test_too_few_slots_makes_every_user_wait(self) -> None:
        self.assertGreater(load_test(limit=150)["p95 wait"], 30)

    def test_tripling_the_limit_removes_the_queue(self) -> None:
        self.assertLess(load_test(limit=450)["p95 wait"], 5)

    def test_admission_control_keeps_waits_short_for_those_admitted(self) -> None:
        r = load_test(limit=150, admit=50)
        self.assertEqual(r["served"] + r["turned away"], 1000)
        self.assertLess(r["p95 wait"], load_test(limit=150)["p95 wait"] / 2)


class TestRestarts(unittest.TestCase):
    def test_without_keys_a_restart_pays_twice(self) -> None:
        self.assertEqual(restart_test(False)["paid twice"], 10)

    def test_with_keys_every_session_finishes_and_pays_once(self) -> None:
        self.assertEqual(restart_test(True), {"sessions": 100, "finished": 100, "refunds sent": 100, "paid twice": 0})




from ch05.deeper import little, priority, retries, step_cap, tokens  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_littles_law(self) -> None:
        self.assertEqual(little(2, 10), 20)

    def test_retries_turn_an_overload_into_wasted_work(self) -> None:
        self.assertEqual(retries(False)["wasted"], 0)
        self.assertGreater(retries(True)["wasted"], retries(True)["useful"])

    def test_history_grows_with_the_square_of_turns(self) -> None:
        self.assertGreater(tokens(40, None), 3 * tokens(20, None))
        self.assertLess(tokens(40, 6), tokens(40, None) / 2)

    def test_priority_shortens_the_wait_of_sessions_mid_action(self) -> None:
        self.assertLess(priority(True), priority(False) / 5)

    def test_a_step_cap_bounds_the_looping_sessions(self) -> None:
        self.assertLess(step_cap(20)["model steps"], step_cap(None)["model steps"] * 0.75)
