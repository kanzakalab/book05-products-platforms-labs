from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch01.architecture import LAYERS, by_layer, components, gaps, latency_budget, tenant_readiness  # noqa: E402

G = gaps()


class TestMap(unittest.TestCase):
    def test_sixteen_components_cover_all_seven_layers(self) -> None:
        self.assertEqual(len(components()), 16)
        self.assertTrue(all(by_layer()[layer] for layer in LAYERS))

    def test_three_cross_cutting_concerns_have_no_component(self) -> None:
        self.assertEqual(G["cross-cutting concerns with no component"],
                         ["identity and tenancy", "metering", "policy and security"])


class TestGaps(unittest.TestCase):
    def test_ten_stateful_components_keep_no_tenant(self) -> None:
        self.assertEqual(len(G["state without a tenant"]), 10)
        self.assertEqual(tenant_readiness(), {"stateful": 12, "tenant-scoped": 2, "share": 0.17})

    def test_the_index_and_the_provider_have_no_fallback(self) -> None:
        self.assertEqual(G["sync path without a fallback"], ["search index", "provider client"])

    def test_one_component_has_no_owner_and_three_have_no_tests(self) -> None:
        self.assertEqual((G["no owner"], G["untested"]), (["phone desk tool"], ["glossary", "answer cache", "phone desk tool"]))


class TestLatency(unittest.TestCase):
    def test_the_provider_is_three_quarters_of_the_sync_path(self) -> None:
        lb = latency_budget()
        self.assertEqual((lb["sum of p95s"], lb["headroom"], lb["largest"], lb["largest share"]),
                         (3.93, 1.07, ("provider client", 2.9), 0.74))




from ch01.deeper import blast_radius, fanout, parallel, percentile_sum, series  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_series_is_worse_than_its_weakest_and_parallel_better(self) -> None:
        self.assertLess(series(0.999, 0.995), 0.995)
        self.assertGreater(parallel(0.995, 0.995), 0.9999)

    def test_percentiles_do_not_add(self) -> None:
        r = percentile_sum()
        self.assertGreater(r["sum of p95s"], r["p95 of the sum"])

    def test_the_provider_takes_the_product_with_it(self) -> None:
        self.assertIn("chat widget", blast_radius("provider"))
        self.assertNotIn("chat widget", blast_radius("queue"))

    def test_fan_out_makes_rare_slowness_common(self) -> None:
        self.assertEqual(fanout(20), 0.182)
