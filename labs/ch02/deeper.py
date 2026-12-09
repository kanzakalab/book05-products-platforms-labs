"""Chapter 2, further experiments: shared capacity left idle by fixed quotas, destroying a tenant's
key, per-tenant backup restore, and the cost of pooled and siloed tenancy.

    python3 labs/ch02/deeper.py
"""

from __future__ import annotations

import hashlib


def share(capacity: int, demand: dict[str, int], weights: dict[str, int], borrow: bool) -> dict[str, int]:
    """Units served this second. Without `borrow` each tenant has only its fixed quota; with it, unused
    capacity goes to those still waiting, by weight."""
    total = sum(weights.values())
    got = {t: min(demand[t], capacity * weights[t] // total) for t in demand}
    if borrow:
        spare = capacity - sum(got.values())
        while spare and any(demand[t] > got[t] for t in demand):
            t = min((x for x in demand if demand[x] > got[x]), key=lambda x: (got[x] / weights[x], x))
            got[t] += 1
            spare -= 1
    return got


def xor(data: bytes, key: bytes) -> bytes:
    """A teaching stand-in for encryption. Real systems use an authenticated cipher from a vetted library."""
    stream = b"".join(hashlib.sha256(key + i.to_bytes(4, "big")).digest() for i in range(len(data) // 32 + 1))
    return bytes(a ^ b for a, b in zip(data, stream))


def shred() -> dict:
    keys = {"meghdut": b"k-meghdut", "nodi": b"k-nodi"}
    backup = {t: xor(f"{t}: confidential".encode(), k) for t, k in keys.items()}
    del keys["nodi"]
    return {t: (xor(v, keys[t]).decode() if t in keys else "unreadable") for t, v in backup.items()}


def monthly_cost(tenants: int, pooled_base: int = 90_000, pooled_each: int = 1_000, silo_each: int = 18_000) -> dict:
    """Placeholder taka a month."""
    return {"pooled": pooled_base + tenants * pooled_each, "siloed": tenants * silo_each}


if __name__ == "__main__":
    demand, weights = {"ledgerline": 5, "meghdut": 100, "nodi": 0}, {"ledgerline": 4, "meghdut": 2, "nodi": 2}
    for borrow in (False, True):
        print(f"borrow={borrow}:", share(80, demand, weights, borrow))
    print("after destroying nodi's key:", shred())
    for n in (3, 6, 20):
        print(f"{n} tenants:", monthly_cost(n))
