from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch09.data_product import CONTRACT, build, check, demo, probe, query, QUESTION  # noqa: E402


class TestDataProduct(unittest.TestCase):
    def test_the_demo_returns_another_tenants_internal_procedure(self) -> None:
        self.assertEqual(demo(False)[0], "MG-INT-01")

    def test_with_tenant_fields_the_prospect_sees_nothing_of_others(self) -> None:
        self.assertEqual(demo(True), [])

    def test_the_contract_refuses_the_first_version(self) -> None:
        self.assertEqual(check(CONTRACT, build(False)), ["5 rows lack 'tenant'", "5 rows lack 'audience'"])
        self.assertEqual(check(CONTRACT, build(True)), [])

    def test_the_probe_finds_every_pair_and_then_none(self) -> None:
        self.assertEqual(probe(False), {"probes": 6, "leaks": 6})
        self.assertEqual(probe(True), {"probes": 6, "leaks": 0})

    def test_audience_hides_the_internal_procedure_from_other_roles(self) -> None:
        self.assertNotIn("MG-INT-01", query(build(True), QUESTION, "meghdut"))
        self.assertIn("MG-INT-01", query(build(True), QUESTION, "meghdut", "head office"))




from ch09.deeper import affected, aggregate, inferred, serve, uncovered  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_lineage_finds_every_derived_row(self) -> None:
        self.assertEqual(affected("MG-INT-01"), [("returns-table", "row-3"), ("search-index", "chunk-9")])

    def test_stale_data_is_labelled(self) -> None:
        self.assertEqual(serve(10, 11, 1), "fresh")
        self.assertTrue(serve(10, 14, 1).startswith("stale"))

    def test_an_average_of_two_reveals_the_other(self) -> None:
        values = {"meghdut": 7, "nodi": 3}
        self.assertEqual(inferred(values, "nodi"), 7)
        self.assertTrue(aggregate(values).startswith("refused"))

    def test_enumeration_finds_the_unprobed_stores(self) -> None:
        self.assertEqual(uncovered(), ["documents", "returns-table"])
