"""Chapter 13, cross-book topic: one hash chain per tenant, so that each tenant verifies its own records
with its own daily heads and sees no other tenant's.

    python3 labs/ch13/audit.py
"""

from __future__ import annotations

import hashlib
import json


def link(prev: str, body: dict) -> str:
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()


def chain(records: list[dict]) -> list[dict]:
    out, prev = [], "start"
    for r in records:
        prev = link(prev, r)
        out.append({**r, "hash": prev})
    return out


def verify(log: list[dict], head: str) -> bool:
    prev = "start"
    for r in log:
        body = {k: v for k, v in r.items() if k != "hash"}
        prev = link(prev, body)
        if prev != r["hash"]:
            return False
    return prev == head


RECORDS = [{"tenant": t, "n": i, "event": "answered"} for i in range(6) for t in ("meghdut", "nodi")]


def shared() -> dict:
    """One chain for everyone: Meghdut must be given Nodi's records to check its own."""
    log = chain(RECORDS)
    mine = [r for r in log if r["tenant"] == "meghdut"]
    return {"meghdut alone verifies": verify(mine, log[-1]["hash"]),
            "records meghdut must see": len(log), "of which another tenant's": len(log) - len(mine)}


def per_tenant() -> dict:
    logs = {t: chain([r for r in RECORDS if r["tenant"] == t]) for t in ("meghdut", "nodi")}
    heads = {t: log[-1]["hash"] for t, log in logs.items()}
    altered = [dict(r) for r in logs["meghdut"]]
    altered[2]["event"] = "handed off"
    return {"meghdut alone verifies": verify(logs["meghdut"], heads["meghdut"]),
            "records meghdut must see": len(logs["meghdut"]), "of which another tenant's": 0,
            "alteration found": not verify(altered, heads["meghdut"])}


if __name__ == "__main__":
    print("one chain:        ", shared())
    print("a chain per tenant:", per_tenant())
