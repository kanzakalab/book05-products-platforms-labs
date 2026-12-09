from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch03.metering import (arrivals, calls, close_period, half_up, invoice, lost_events, meter,  # noqa: E402
                           payments, reconcile)


class TestMetering(unittest.TestCase):
    def test_counting_every_delivery_overbills(self) -> None:
        self.assertGreater(reconcile(meter(False), calls())["gap"], 0.02)

    def test_one_row_per_event_id_matches_the_provider_exactly(self) -> None:
        r = reconcile(meter(True), calls())
        self.assertEqual((r["gap"], r["within tolerance"]), (0.0, True))

    def test_lost_events_show_as_a_gap(self) -> None:
        self.assertTrue(lost_events(0.005)["within tolerance"])
        self.assertFalse(lost_events(0.02)["within tolerance"])


class TestBilling(unittest.TestCase):
    def test_invoice_is_fee_plus_extra_plus_vat_in_minor_units(self) -> None:
        i = invoice("meghdut", 10_100)
        self.assertEqual((i["net"], i["vat"], i["total"]), (1_518_000, 227_700, 1_745_700))

    def test_half_up_rounds_a_half_away_from_zero(self) -> None:
        self.assertEqual((half_up(1, 2), half_up(3, 2), half_up(149, 100)), (1, 2, 1))

    def test_late_events_become_an_adjustment_and_none_is_lost(self) -> None:
        r = close_period(arrivals())
        self.assertEqual(sum(r.values()), 10_000)
        self.assertGreater(r["adjustment on the next"], 0)

    def test_a_repeated_payment_callback_is_credited_once(self) -> None:
        self.assertEqual(payments(), ["part paid", "duplicate", "paid", "unknown invoice"])




from ch03.deeper import alerts, busy_month, largest_remainder, margins, prorate, split_check  # noqa: E402


class TestPricing(unittest.TestCase):
    def test_a_bangla_heavy_tenant_earns_less_at_the_same_price(self) -> None:
        m = margins()
        self.assertLess(m["meghdut"][1], m["priced on (mostly English)"][1] - 0.15)

    def test_largest_remainder_parts_add_to_the_total(self) -> None:
        self.assertEqual(sum(largest_remainder(100, {"a": 1, "b": 1, "c": 1}).values()), 100)
        s = split_check()
        self.assertEqual(s["largest remainder"], s["bill"])

    def test_proration_charges_each_plan_for_its_days(self) -> None:
        self.assertEqual(prorate(1_500_000, 2_400_000, 11), 2_100_000)
        self.assertEqual(prorate(100, 100, 17), 100)

    def test_the_projection_fires_before_the_quota_is_used(self) -> None:
        names = [k for _, k in alerts(busy_month())]
        self.assertEqual(names, ["projected over quota", "80% used", "quota used"])


from ch03.margin import RATIO, review_due, table  # noqa: E402


class TestMargin(unittest.TestCase):
    def test_support_time_reorders_the_tenants(self) -> None:
        t = table()
        self.assertGreater(t["nodi"][0], t["meghdut"][0])
        self.assertLess(t["nodi"][1], t["meghdut"][1])

    def test_one_high_month_is_not_a_review(self) -> None:
        self.assertEqual(review_due(RATIO, 1500), 6)
        self.assertIsNone(review_due([1500, 1900, 1500], 1500))


from ch03.mdx import credit_note, mdx1, validate, vat_half_away, vat_on_total  # noqa: E402


class TestMdx1(unittest.TestCase):
    def test_half_away_from_zero_for_invoices_and_credits(self) -> None:
        self.assertEqual((vat_half_away(10), vat_half_away(-10)), (2, -2))

    def test_the_mdx1_invoice_validates_and_vat_on_the_whole_differs(self) -> None:
        doc = mdx1()
        self.assertEqual(validate(doc), [])
        self.assertNotEqual(vat_on_total(), doc["total"])
        self.assertEqual(validate({**doc, "total": vat_on_total()}), ["invoice total is not the sum of line totals"])

    def test_a_credit_note_uses_a_negative_quantity_and_validates(self) -> None:
        cn = credit_note(mdx1(), 2, 30)
        self.assertEqual((cn["lines"][0]["qty"], cn["lines"][0]["net"], validate(cn)), (-30, -5400, []))
