"""PolicyDesk v5's release gate: every earlier chapter's check, run together, per tenant. Ships only
when all pass.

    python3 labs/ch13/release.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.tenancy import Platform as Stores, leakage_suite, resolve, REQUIRED  # noqa: E402
from ch03.metering import calls, meter, payments, reconcile  # noqa: E402
from ch04.gateway import burst, cache_check, outage_run  # noqa: E402
from ch05.scale import restart_test  # noqa: E402
from ch07.offline import deletion, flaky_sync  # noqa: E402
from ch09.data_product import CONTRACT, build, check, probe  # noqa: E402
from ch10.registry import SERVERS, vet  # noqa: E402

TENANTS = ["ledgerline", "meghdut"]


def checks(keyed_product: bool = True, dedupe: bool = True) -> list[tuple[str, bool]]:
    outage = outage_run(True)
    sync = flaky_sync()
    return [
        ("leakage suite: zero leaks", leakage_suite(Stores())["leaks"] == 0),
        ("data product: contract and probe", not check(CONTRACT, build(keyed_product))
         and probe(keyed_product)["leaks"] == 0),
        ("every live tenant configured", all(resolve(t)[k] is not None for t in TENANTS for k in REQUIRED)),
        ("invoices reconcile within 1%", reconcile(meter(dedupe), calls())["within tolerance"]),
        ("payments credited once", payments()[1] == "duplicate"),
        ("outage: handoffs only where policy forbids failover", list(outage["handoffs by tenant"]) == ["bank-prospect"]),
        ("limits isolate tenants", burst()["ledgerline"] == "primary"),
        ("cache crosses no tenant", cache_check()["same words, other tenant"] != "cache"),
        ("restart pays once", restart_test(True)["paid twice"] == 0),
        ("offline: deletions and sync", deletion(True) == "not available offline"
         and sync["queued"] == sync["stored on server"]),
        ("connected tool servers vetted", all(not vet(SERVERS[n]) for n in ("orders", "refunds"))),
    ]


def decision(results: list[tuple[str, bool]]) -> str:
    failed = [name for name, ok in results if not ok]
    return "ship" if not failed else "do not ship: " + "; ".join(failed)


if __name__ == "__main__":
    results = checks()
    for name, ok in results:
        print(f"{'pass' if ok else 'FAIL'}  {name}")
    print("PolicyDesk v5:", decision(results))
    print("with May's data product:", decision(checks(keyed_product=False)))
