from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch06.voice import barge_in, confirm_amount, endpointing, first_audio  # noqa: E402


class TestLatency(unittest.TestCase):
    def test_batch_stages_are_far_over_a_second(self) -> None:
        self.assertGreater(first_audio("batch")["p50"], 3.0)

    def test_streaming_stages_meet_one_second_for_most_turns(self) -> None:
        self.assertGreater(first_audio("stream", 0.2)["under 1 s"], 0.5)
        self.assertLess(first_audio("stream")["p95"], 1.6)

    def test_overlapping_work_with_the_silence_gets_most_turns_under_a_second(self) -> None:
        self.assertGreater(first_audio("overlap")["under 1 s"], 0.7)


class TestTurnTaking(unittest.TestCase):
    def test_a_shorter_silence_cuts_more_callers_off(self) -> None:
        self.assertGreater(endpointing(0.2), endpointing(0.4))
        self.assertGreater(endpointing(0.4), endpointing(0.7))

    def test_barge_in_records_only_what_was_heard(self) -> None:
        self.assertEqual(barge_in(4.5, ["a", "b", "c"]), {"heard": ["a", "b"], "not heard": ["c"]})

    def test_amounts_are_read_back_in_bangla_with_lakh_grouping(self) -> None:
        self.assertEqual(confirm_amount(150000), "১,৫০,০০০")
        self.assertEqual(confirm_amount(950), "৯৫০")




from ch06.deeper import error_rates, filler, threshold_policy, wasted_retrievals  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_adaptive_silence_cuts_fewer_callers_off(self) -> None:
        one, adaptive = threshold_policy(0.4, 0.4), threshold_policy(0.3, 1.0)
        self.assertLess(adaptive["cut off"], one["cut off"])

    def test_a_longer_silence_wastes_more_speculative_work(self) -> None:
        self.assertGreater(wasted_retrievals(0.7), wasted_retrievals(0.4))

    def test_numbers_fail_more_often_than_words(self) -> None:
        r = error_rates()
        self.assertGreater(r["number error rate"], 3 * r["word error rate"])

    def test_filler_is_rare_when_the_threshold_clears_normal_turns(self) -> None:
        self.assertLess(filler(1.5), filler(1.0))
