from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch11.platform_api import FIXED, NODI, Platform, onboarding  # noqa: E402

LOG = onboarding()


class TestOnboarding(unittest.TestCase):
    def test_a_missing_value_blocks_activation_and_says_which(self) -> None:
        self.assertEqual(LOG[0]["message"], "blocked at config: missing handoff_queue")

    def test_a_failure_half_way_resumes_where_it_stopped(self) -> None:
        self.assertEqual((LOG[1]["message"], LOG[1]["done"]), ("failed at documents: try again", 2))
        self.assertEqual(LOG[2]["status"], "active")

    def test_repeating_a_request_does_nothing_twice(self) -> None:
        self.assertEqual(LOG[4], {"actions performed": 6, "distinct": 6})

    def test_a_small_golden_set_blocks(self) -> None:
        spec = {**FIXED, "golden_cases": 12}
        self.assertEqual(Platform().apply(spec, "k")["message"], "blocked at golden set: 12 cases, need 30")

    def test_a_leak_blocks(self) -> None:
        self.assertEqual(Platform().apply({**FIXED, "leaks": 1}, "k")["status"], "pending")




from ch11.deeper import LOG as CALLS, Keys, delays, old_callers, two_admins  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_a_reused_key_with_a_different_body_is_rejected(self) -> None:
        k = Keys()
        self.assertEqual((k.check("a", {"x": 1}), k.check("a", {"x": 1})), ("new", "replay"))
        self.assertTrue(k.check("a", {"x": 2}).startswith("rejected"))

    def test_the_second_writer_of_a_version_must_read_again(self) -> None:
        self.assertEqual(two_admins(), ["ok", "conflict: read again"])

    def test_delays_stay_under_the_growing_bound(self) -> None:
        self.assertTrue(all(d <= min(30, 2 ** i) for i, d in enumerate(delays())))

    def test_remaining_callers_are_named_by_tenant(self) -> None:
        self.assertEqual(old_callers(CALLS), {"meghdut": 3, "ledgerline": 1})


from ch11.events import run as events  # noqa: E402


class TestEvents(unittest.TestCase):
    def test_only_genuine_fresh_first_deliveries_are_accepted(self) -> None:
        self.assertEqual([r for _, r in events()],
                         ["accepted", "repeat: ignored", "rejected: bad signature", "rejected: too old",
                          "rejected: bad signature", "accepted"])


from ch11.style import run as styles  # noqa: E402


class TestStyleRules(unittest.TestCase):
    def test_each_tenant_fails_only_on_its_own_rule(self) -> None:
        self.assertEqual(styles(False), [[], ["bangla digits in bangla answers"], [], ["medicine names in english"]])

    def test_one_rubric_for_all_fails_a_correct_nodi_answer(self) -> None:
        self.assertEqual(styles(True)[2], ["bangla digits in bangla answers"])
