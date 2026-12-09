from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch00.second_customer import (bill, leakage, queueing, role_visibility, shared_cache,  # noqa: E402
                                  single_tenant_assumptions, unit_economics)
from shared.tenancy.corpus import DOCS, QUESTIONS  # noqa: E402

SHARED, FILTERED = leakage(False), leakage(True)
FIFO, FAIR = queueing("fifo"), queueing("fair")


class TestCorpus(unittest.TestCase):
    def test_two_tenants_with_one_confidential_document(self) -> None:
        self.assertEqual(sorted({d["tenant"] for d in DOCS}), ["ledgerline", "meghdut"])
        self.assertEqual([d["id"] for d in DOCS if d.get("confidential")], ["MG-INT-01"])
        self.assertEqual({t: len(q) for t, q in QUESTIONS.items()}, {"ledgerline": 15, "meghdut": 15})


class TestLeakage(unittest.TestCase):
    def test_accuracy_looks_the_same_with_or_without_the_filter(self) -> None:
        for t in QUESTIONS:
            self.assertEqual((SHARED[t]["right document first"], FILTERED[t]["right document first"]), (14, 14))

    def test_a_shared_index_puts_another_tenants_document_in_context(self) -> None:
        self.assertEqual(SHARED["ledgerline"]["context with another tenant"], 7)
        self.assertEqual(SHARED["meghdut"]["context with another tenant"], 2)

    def test_one_ledgerline_question_receives_meghduts_internal_procedure(self) -> None:
        self.assertEqual(SHARED["ledgerline"]["context with a confidential document"], 1)

    def test_the_tenant_filter_removes_every_leak(self) -> None:
        self.assertEqual(sum(r["context with another tenant"] for r in FILTERED.values()), 0)


class TestNoisyNeighbour(unittest.TestCase):
    def test_fifo_makes_ledgerline_wait_behind_meghduts_batch(self) -> None:
        self.assertEqual((FIFO["ledgerline p50 wait"], FIFO["ledgerline p95 wait"]), (1236.7, 1454.2))

    def test_fair_queueing_keeps_ledgerline_fast_and_delays_the_batch_a_little(self) -> None:
        self.assertEqual((FAIR["ledgerline p50 wait"], FAIR["ledgerline p95 wait"]), (0.8, 2.3))
        self.assertEqual((FIFO["meghdut batch done at"], FAIR["meghdut batch done at"]), (1628, 1738))


class TestBillAndConfig(unittest.TestCase):
    def test_a_seventh_of_the_bill_cannot_be_attributed(self) -> None:
        b = bill()
        self.assertEqual((b["invoice poisha"], b["share unattributed"]), (90665, 0.152))
        self.assertEqual(b["split"], {"ledgerline": 37273, "meghdut": 39639, "unknown": 13752})

    def test_model_cost_is_an_eighth_of_the_plan_price_per_question(self) -> None:
        self.assertEqual(unit_economics(), {"model cost per question (poisha)": 18.1,
                                            "plan price per question (poisha)": 150.0,
                                            "model cost share of price": 0.121})

    def test_the_prompt_is_written_for_one_company(self) -> None:
        self.assertEqual(single_tenant_assumptions(), ["Ledgerline", "45 days", "Ledgerline Support"])


class TestCacheAndRoles(unittest.TestCase):
    def test_a_shared_cache_answers_meghdut_with_ledgerlines_answers(self) -> None:
        c = shared_cache(False)
        self.assertEqual((c["cache hits"], c["answers from another tenant"]), (5, 5))
        self.assertEqual(c["examples"][0], ("how long does a bKash refund take", "POL-PAY-01"))

    def test_a_cache_keyed_by_tenant_never_crosses_and_saves_nothing_here(self) -> None:
        self.assertEqual(shared_cache(True), {"cache hits": 0, "answers from another tenant": 0, "examples": []})

    def test_store_managers_need_a_role_filter_inside_the_tenant(self) -> None:
        r = role_visibility()
        self.assertEqual(r["tenant filter only"]["contexts with the internal procedure"], 6)
        self.assertEqual(r["tenant and role filter"]["contexts with the internal procedure"], 0)


if __name__ == "__main__":
    unittest.main()
