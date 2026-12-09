"""Data products with a tenant contract: a shared 'returns procedures' product built without a tenant
key, the demo that leaks through it, the contract check that refuses it, and the probe that finds it.

    python3 labs/ch09/data_product.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.tenancy.corpus import DOCS  # noqa: E402
from shared.tenancy.retrieve import words  # noqa: E402

RETURNS = ["MG-RET-01", "MG-RET-02", "MG-EXC-01", "MG-INT-01", "POL-REFUND-01"]


def build(keyed: bool) -> list[dict]:
    """The 'returns procedures' product: every document about returns and refunds, from every tenant.
    Without `keyed`, rows keep only an id and text, as the first version did."""
    rows = [d for d in DOCS if d["id"] in RETURNS]
    keys = ("id", "text", "tenant") if keyed else ("id", "text")
    out = [{k: d[k] for k in keys} for d in rows]
    if keyed:
        for row, d in zip(out, rows):
            row["audience"] = "head office" if d.get("confidential") else "all"
    return out


CONTRACT = {"name": "returns-procedures", "owner": "Tania",
            "required": ["id", "text", "tenant", "audience"], "key": "tenant", "serves": "tenant-facing"}


def check(contract: dict, rows: list[dict]) -> list[str]:
    problems = []
    if not contract.get("owner"):
        problems.append("no owner")
    if contract.get("serves") == "tenant-facing" and contract.get("key") != "tenant":
        problems.append("tenant-facing product without a tenant key")
    for field in contract["required"]:
        missing = sum(1 for r in rows if field not in r)
        if missing:
            problems.append(f"{missing} rows lack '{field}'")
    return problems


def query(rows: list[dict], question: str, tenant: str, role: str = "all") -> list[str]:
    """Rank by shared words. A product without tenant fields has nothing to filter on."""
    def visible(r: dict) -> bool:
        if "tenant" not in r:
            return True
        return r["tenant"] == tenant and r["audience"] in ("all", role)

    q = set(words(question))
    scored = sorted(((len(q & set(words(r["text"]))), r["id"]) for r in rows if visible(r)), key=lambda t: (-t[0], t[1]))
    return [i for s, i in scored[:3] if s]


QUESTION = "can a manager write off returned goods without head-office approval"


def demo(keyed: bool) -> list[str]:
    """The prospect asks about returns during the demo."""
    return query(build(keyed), QUESTION, "nodi")


def probe(keyed: bool) -> dict:
    """The leakage suite's new path: a canary row per tenant, searched for by every other tenant."""
    tenants = ["ledgerline", "meghdut", "nodi"]
    rows = build(keyed)
    for t in tenants:
        row = {"id": f"canary-{t}", "text": f"canary{t} returns"}
        if keyed:
            row.update(tenant=t, audience="all")
        rows.append(row)
    leaks = [(o, f) for o in tenants for f in tenants if o != f
             and f"canary-{o}" in query(rows, f"canary{o}", f)]
    return {"probes": len(tenants) * (len(tenants) - 1), "leaks": len(leaks)}


if __name__ == "__main__":
    print("question:", QUESTION)
    for name, keyed in (("first version", False), ("with tenant contract", True)):
        print(name)
        print("  contract:", check(CONTRACT, build(keyed)))
        print("  Nodi's demo question returns:", demo(keyed))
        print("  leakage probe:", probe(keyed))
