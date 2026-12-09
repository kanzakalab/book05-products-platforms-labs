from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch13.release import checks, decision  # noqa: E402


class TestRelease(unittest.TestCase):
    def test_every_check_passes_for_v5(self) -> None:
        results = checks()
        self.assertEqual((len(results), decision(results)), (11, "ship"))

    def test_the_unkeyed_data_product_blocks_the_release(self) -> None:
        self.assertEqual(decision(checks(keyed_product=False)), "do not ship: data product: contract and probe")

    def test_counting_duplicates_blocks_the_release(self) -> None:
        self.assertEqual(decision(checks(dedupe=False)), "do not ship: invoices reconcile within 1%")




from ch13.deeper import budget_minutes, burn, report  # noqa: E402


class TestFurther(unittest.TestCase):
    def test_the_error_budget_in_minutes(self) -> None:
        self.assertEqual(budget_minutes(0.999), 43.2)

    def test_burn_is_reported_per_tenant(self) -> None:
        self.assertEqual(burn({"meghdut": 31})["meghdut"], "72% of budget")

    def test_the_report_names_what_was_not_probed(self) -> None:
        self.assertIn("returns-table", report("meghdut")[-1])


from ch13.gates import table  # noqa: E402

GATES = table()


class TestManyTenants(unittest.TestCase):
    def test_uncorrected_gates_block_most_harmless_releases_at_thirty_tenants(self) -> None:
        self.assertGreater(GATES[-1]["harmless blocked"], 0.9)

    def test_correction_keeps_false_blocks_low_and_costs_detection(self) -> None:
        self.assertLess(GATES[-1]["corrected"], 0.08)
        self.assertLess(GATES[-1]["caught, corrected"], GATES[0]["caught, corrected"])


from ch13.audit import per_tenant, shared  # noqa: E402


class TestAuditChains(unittest.TestCase):
    def test_a_shared_chain_cannot_be_checked_without_others_records(self) -> None:
        self.assertEqual(shared(), {"meghdut alone verifies": False, "records meghdut must see": 12,
                                    "of which another tenant's": 6})

    def test_a_chain_per_tenant_verifies_alone_and_finds_alteration(self) -> None:
        self.assertEqual(per_tenant(), {"meghdut alone verifies": True, "records meghdut must see": 6,
                                        "of which another tenant's": 0, "alteration found": True})
