from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.tenancy import (Platform, burst_limit, filtering, leakage_suite, resolve, validate,  # noqa: E402
                          weighted_share)

F = filtering()


class TestFiltering(unittest.TestCase):
    def test_filtering_before_retrieval_serves_every_tenant(self) -> None:
        self.assertEqual({t: r["pre-filter"] for t, r in F.items()},
                         {"ledgerline": 1.0, "meghdut": 1.0, "nodi": 1.0, "padma": 1.0})

    def test_filtering_after_retrieval_starves_the_small_tenants(self) -> None:
        self.assertEqual({t: r["post-filter"] for t, r in F.items()},
                         {"ledgerline": 1.0, "meghdut": 1.0, "nodi": 0.55, "padma": 0.15})


class TestLeakageSuite(unittest.TestCase):
    def test_the_suite_finds_the_trace_search_that_forgot_the_tenant(self) -> None:
        self.assertEqual(leakage_suite(Platform(trace_search_bug=True)),
                         {"probes": 120, "leaks": 12, "by path": {"traces": 12}})

    def test_with_the_fix_every_probe_comes_back_empty(self) -> None:
        self.assertEqual(leakage_suite(Platform())["leaks"], 0)


class TestFairness(unittest.TestCase):
    def test_shares_follow_plan_weights(self) -> None:
        self.assertEqual(weighted_share(), {"ledgerline": 0.5, "meghdut": 0.25, "nodi": 0.125, "padma": 0.125})

    def test_a_token_bucket_admits_a_burst_then_the_rate(self) -> None:
        self.assertEqual(burst_limit(), {"sent": 300, "admitted": 39, "refused": 261})


class TestConfiguration(unittest.TestCase):
    def test_overrides_win_and_defaults_fill_the_rest(self) -> None:
        m = resolve("meghdut")
        self.assertEqual((m["signature"], m["languages"], m["show_sources"]["store manager"]),
                         ("Meghdut Store Support", ["bn", "en"], False))

    def test_validation_names_what_each_new_tenant_is_missing(self) -> None:
        self.assertEqual(validate(), {"nodi": ["handoff_queue"], "padma": ["signature", "handoff_queue"]})




from ch02.deeper import monthly_cost, share, shred  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_borrowing_uses_idle_capacity_and_never_exceeds_it(self) -> None:
        demand, weights = {"a": 5, "b": 100, "c": 0}, {"a": 4, "b": 2, "c": 2}
        self.assertEqual(share(80, demand, weights, False), {"a": 5, "b": 20, "c": 0})
        self.assertEqual(share(80, demand, weights, True), {"a": 5, "b": 75, "c": 0})

    def test_destroying_a_key_leaves_only_that_tenant_unreadable(self) -> None:
        self.assertEqual(shred(), {"meghdut": "meghdut: confidential", "nodi": "unreadable"})

    def test_siloing_is_cheaper_only_for_very_few_tenants(self) -> None:
        self.assertLess(monthly_cost(3)["siloed"], monthly_cost(3)["pooled"])
        self.assertGreater(monthly_cost(20)["siloed"], monthly_cost(20)["pooled"])


from ch02.rebuild import run as rebuild  # noqa: E402


class TestRebuild(unittest.TestCase):
    def test_changes_during_a_rebuild_are_lost_without_dual_writes(self) -> None:
        r = rebuild(False)
        self.assertEqual((r["differ"], r["switch"]), (["D0", "D1"], "refused: 2 documents differ"))

    def test_with_dual_writes_the_new_version_matches_and_goes_live(self) -> None:
        self.assertEqual(rebuild(True), {"differ": [], "switch": "switched", "nodi untouched": "nodi text"})
