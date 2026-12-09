"""Usage metering and billing: idempotent events, rating in integer minor units, invoices, payment
callbacks, and reconciliation against the provider's invoice.

    python3 labs/ch03/metering.py
"""

from __future__ import annotations

import random
from collections import Counter

PRICE_PER_1K = 12                      # poisha per 1,000 tokens: a placeholder provider price
VAT_PERCENT = 15
PLANS = {                              # monthly fee (minor units), included questions, price per extra question
    "meghdut": {"currency": "BDT", "fee": 1_500_000, "included": 10_000, "extra": 180},
    "export-client": {"currency": "USD", "fee": 15_000, "included": 10_000, "extra": 2},
}


def calls(seed: int = 5, n: int = 20_000) -> list[dict]:
    """One month of model calls as they really happened. `id` is assigned once, where the call is made."""
    rng = random.Random(seed)
    return [{"id": f"call-{i:05d}", "tenant": rng.choices(["meghdut", "export-client", "ledgerline"], [6, 2, 2])[0],
             "question": f"q-{i:05d}", "tokens": rng.randint(600, 2400)} for i in range(n)]


def deliver(events: list[dict], seed: int = 6, duplicate: float = 0.03) -> list[dict]:
    """At-least-once delivery: every event arrives, some arrive twice."""
    rng = random.Random(seed)
    out = []
    for e in events:
        out.append(e)
        if rng.random() < duplicate:
            out.append(dict(e))
    return out


class Meter:
    """Stores one row per event id. A second delivery of the same id changes nothing."""

    def __init__(self, dedupe: bool = True):
        self.dedupe, self.rows, self.seen = dedupe, [], set()

    def record(self, event: dict) -> bool:
        if self.dedupe and event["id"] in self.seen:
            return False
        self.seen.add(event["id"])
        self.rows.append(event)
        return True

    def usage(self, tenant: str) -> dict:
        rows = [r for r in self.rows if r["tenant"] == tenant]
        return {"calls": len(rows), "questions": len({r["question"] for r in rows}) if self.dedupe else len(rows),
                "tokens": sum(r["tokens"] for r in rows)}


def meter(dedupe: bool) -> Meter:
    m = Meter(dedupe)
    for e in deliver(calls()):
        m.record(e)
    return m


def half_up(numerator: int, denominator: int) -> int:
    """Round a non-negative fraction half up, in integers."""
    return (2 * numerator + denominator) // (2 * denominator)


def invoice(tenant: str, questions: int) -> dict:
    """Plan fee plus extra questions, VAT on the net, all in integer minor units."""
    plan = PLANS[tenant]
    extra = max(0, questions - plan["included"])
    net = plan["fee"] + extra * plan["extra"]
    vat = half_up(net * VAT_PERCENT, 100) if plan["currency"] == "BDT" else 0   # placeholder tax rule
    return {"currency": plan["currency"], "questions": questions, "extra": extra, "net": net, "vat": vat,
            "total": net + vat}


def reconcile(m: Meter, truth: list[dict], tolerance: float = 0.01) -> dict:
    """Metered cost against the provider's invoice, which counts every call that happened exactly once."""
    provider = sum(c["tokens"] for c in truth) * PRICE_PER_1K // 1000
    metered = sum(r["tokens"] for r in m.rows) * PRICE_PER_1K // 1000
    gap = (metered - provider) / provider
    return {"provider poisha": provider, "metered poisha": metered, "gap": round(gap, 4),
            "within tolerance": abs(gap) <= tolerance}


def lost_events(rate: float, seed: int = 8) -> dict:
    """A producer that logs and forgets loses a share of events; reconciliation shows how much."""
    rng = random.Random(seed)
    m = Meter()
    for e in calls():
        if rng.random() >= rate:
            m.record(e)
    return reconcile(m, calls())


def close_period(events: list[tuple[int, int]], closed_at: int = 30) -> dict:
    """(day used, day arrived). Events used in the period but arriving after the close become an
    adjustment on the next invoice; a closed invoice is never edited."""
    on_invoice = sum(1 for used, arrived in events if used <= 30 and arrived <= closed_at)
    adjustment = sum(1 for used, arrived in events if used <= 30 and arrived > closed_at)
    return {"on this invoice": on_invoice, "adjustment on the next": adjustment}


def arrivals(seed: int = 9, n: int = 10_000) -> list[tuple[int, int]]:
    """Most events arrive the day they happen; a shop app that was offline sends them days later."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        used = rng.randint(1, 30)
        out.append((used, used + (rng.randint(1, 5) if rng.random() < 0.02 else 0)))
    return out


class Ledger:
    """Payments against invoices. The gateway's transaction id makes a repeated callback harmless."""

    def __init__(self, due: dict[str, int]):
        self.due, self.paid, self.transactions = dict(due), Counter(), set()

    def callback(self, txn: str, invoice_no: str, amount: int) -> str:
        if txn in self.transactions:
            return "duplicate"
        if invoice_no not in self.due:
            return "unknown invoice"
        self.transactions.add(txn)
        self.paid[invoice_no] += amount
        balance = self.due[invoice_no] - self.paid[invoice_no]
        return "paid" if balance == 0 else ("part paid" if balance > 0 else "overpaid")


def payments() -> list[str]:
    ledger = Ledger({"INV-00201": 1_725_000})
    return [ledger.callback("TXN-1", "INV-00201", 1_000_000), ledger.callback("TXN-1", "INV-00201", 1_000_000),
            ledger.callback("TXN-2", "INV-00201", 725_000), ledger.callback("TXN-3", "INV-00999", 100)]


if __name__ == "__main__":
    truth = calls()
    print(f"calls: {len(truth)}, deliveries: {len(deliver(truth))}")
    for name, dedupe in (("count every delivery", False), ("one row per event id", True)):
        m = meter(dedupe)
        print(f"{name}:\n  meghdut {m.usage('meghdut')}\n  reconcile {reconcile(m, truth)}")
    for t in PLANS:
        print(t, invoice(t, meter(True).usage(t)["questions"]))
    for rate in (0.005, 0.02):
        print(f"lost {rate:.1%}:", lost_events(rate))
    print("late events:", close_period(arrivals()))
    print("payment callbacks:", payments())
