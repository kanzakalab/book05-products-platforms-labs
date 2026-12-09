from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch07.offline import delta_size, deletion, flaky_sync, staleness  # noqa: E402


class TestOffline(unittest.TestCase):
    def test_without_tombstones_a_withdrawn_offer_is_still_answered(self) -> None:
        self.assertIn("10 percent", deletion(False))

    def test_with_tombstones_it_is_gone(self) -> None:
        self.assertEqual(deletion(True), "not available offline")

    def test_an_answer_says_its_age_and_stops_when_too_old(self) -> None:
        recent, old = staleness()
        self.assertTrue(recent.endswith("(as of 2 days ago)"))
        self.assertTrue(old.startswith("too old"))

    def test_a_lossy_link_loses_nothing_and_stores_nothing_twice(self) -> None:
        r = flaky_sync()
        self.assertEqual((r["queued"], r["stored on server"]), (200, 200))
        self.assertGreater(r["rounds"], 1)

    def test_only_changes_are_downloaded(self) -> None:
        self.assertEqual(delta_size(), {"full download KB": 1200, "changes only KB": 18})




from ch07.deeper import STORE, conflicts, evict, reconnect, still_holding  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_the_second_edit_of_one_version_is_a_conflict(self) -> None:
        self.assertEqual(conflicts(), ["applied", "conflict: server has 72"])

    def test_jitter_spreads_the_reconnection(self) -> None:
        self.assertLess(reconnect(True), reconnect(False) / 20)

    def test_pinned_documents_are_never_evicted(self) -> None:
        gone = evict(STORE, 2000)
        self.assertEqual(gone, ["old offers", "manual", "catalogue photos"])

    def test_some_shops_hold_a_withdrawn_copy_for_days(self) -> None:
        self.assertGreater(still_holding(3), 0.02)
        self.assertGreater(still_holding(1), still_holding(10))


from ch07.access import STATES, contrast, problems  # noqa: E402


class TestAccess(unittest.TestCase):
    def test_contrast_matches_the_known_extremes(self) -> None:
        self.assertEqual(contrast("#000000", "#FFFFFF"), 21.0)

    def test_the_grey_age_text_fails_and_two_states_lack_bangla(self) -> None:
        self.assertEqual(problems(), ["recent copy: contrast 2.64 below 4.5", "recent copy: no bn label",
                                      "waiting to send: no bn label"])

    def test_the_fixed_screen_has_no_problems(self) -> None:
        fixed = {k: {"age colour": "#5F6368", "labels": {"en": v["labels"]["en"], "bn": "x"}} for k, v in STATES.items()}
        self.assertEqual(problems(fixed), [])
