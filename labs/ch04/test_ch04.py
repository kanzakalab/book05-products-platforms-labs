from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch04.gateway import Breaker, Gateway, Provider, burst, cache_check, outage_run  # noqa: E402

ONE, TWO = outage_run(False), outage_run(True)


class TestFailover(unittest.TestCase):
    def test_failover_serves_most_of_the_outage(self) -> None:
        self.assertGreater(ONE["results"]["handoff"], 250)
        self.assertLess(TWO["results"]["handoff"], 40)

    def test_a_tenant_whose_policy_forbids_the_second_provider_is_handed_off(self) -> None:
        self.assertEqual(list(TWO["handoffs by tenant"]), ["bank-prospect"])

    def test_the_breaker_stops_calling_a_dead_provider(self) -> None:
        self.assertLess(TWO["failed primary calls"], 20)

    def test_the_breaker_closes_again_after_a_good_probe(self) -> None:
        b = Breaker()
        for t in range(3):
            b.record(t, False)
        self.assertFalse(b.allow(10))
        self.assertTrue(b.allow(32))
        b.record(32, True)
        self.assertTrue(b.allow(33))


class TestLimitsAndCache(unittest.TestCase):
    def test_one_tenants_burst_does_not_refuse_another(self) -> None:
        self.assertEqual(burst(), {"meghdut": {"primary": 40, "refused: rate limit": 60}, "ledgerline": "primary"})

    def test_the_cache_is_per_tenant_and_per_prompt_version(self) -> None:
        self.assertEqual(cache_check(), {"first": "primary", "repeat": "cache",
                                         "same words, other tenant": "primary", "after a prompt change": "primary"})

    def test_an_unknown_tenant_is_refused(self) -> None:
        self.assertEqual(Gateway([Provider("primary")]).complete("nobody", "x", 1, 0)[0], "refused: unknown tenant")




from ch04.deeper import boundary, hedged, retry_load, semantic_cache  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_a_fixed_window_admits_twice_the_limit_at_its_edge(self) -> None:
        self.assertEqual(boundary(), {"fixed": 80_000, "sliding": 40_000})

    def test_hedging_cuts_the_tail_for_a_few_percent_more_calls(self) -> None:
        plain, hedge = hedged(None), hedged(2.0)
        self.assertLess(hedge["p99"], plain["p99"] / 2)
        self.assertLess(hedge["calls per request"], 1.06)

    def test_retries_multiply_across_layers(self) -> None:
        self.assertEqual(retry_load(3), 27)

    def test_a_similarity_cache_serves_wrong_answers_before_it_serves_all_right_ones(self) -> None:
        self.assertGreater(semantic_cache(0.6)["wrong answers served"], 0)


from ch04.budgets import Budget, concurrent, hourly, runaway  # noqa: E402


class TestBudgets(unittest.TestCase):
    def test_checking_only_what_was_spent_overshoots_threefold(self) -> None:
        self.assertEqual(concurrent(False), {"calls started": 100, "spent": 3000, "cap": 1000})

    def test_reserving_first_never_passes_the_cap(self) -> None:
        self.assertEqual(concurrent(True), {"calls started": 25, "spent": 750, "cap": 1000})

    def test_settling_frees_the_unused_hold(self) -> None:
        b = Budget(100)
        self.assertTrue(b.reserve(80))
        self.assertFalse(b.reserve(40))
        b.settle(80, 30)
        self.assertTrue(b.reserve(40))

    def test_comparing_with_yesterday_finds_the_loop_not_the_morning(self) -> None:
        use = hourly()
        self.assertEqual(runaway(use), 40)
        self.assertEqual(runaway(use, same_hour=False), 32)
