"""Chapter 11, further experiments: request keys that detect a changed body, optimistic locking,
retry delays, and a version's remaining callers.

    python3 labs/ch11/deeper.py
"""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter


class Keys:
    """Remember each request key with the hash of what it asked."""

    def __init__(self):
        self.seen = {}

    def check(self, key: str, body: dict) -> str:
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        if key not in self.seen:
            self.seen[key] = digest
            return "new"
        return "replay" if self.seen[key] == digest else "rejected: key reused with a different request"


def update(record: dict, expected_version: int, changes: dict) -> str:
    if record["version"] != expected_version:
        return "conflict: read again"
    record.update(changes, version=expected_version + 1)
    return "ok"


def two_admins() -> list[str]:
    record = {"version": 4, "rate": 2.0}
    return [update(record, 4, {"rate": 3.0}), update(record, 4, {"rate": 1.0})]


def delays(attempts: int = 5, base: float = 1.0, cap: float = 30.0, seed: int = 30) -> list[float]:
    """Exponential backoff with full jitter."""
    rng = random.Random(seed)
    return [round(rng.uniform(0, min(cap, base * 2 ** i)), 1) for i in range(attempts)]


def old_callers(log: list[tuple[str, str]], version: str = "v1") -> dict[str, int]:
    return dict(Counter(tenant for tenant, v in log if v == version))


LOG = [("meghdut", "v1")] * 3 + [("meghdut", "v2")] * 90 + [("nodi", "v2")] * 40 + [("ledgerline", "v1")] * 1


if __name__ == "__main__":
    keys = Keys()
    print([keys.check("k1", {"name": "nodi"}), keys.check("k1", {"name": "nodi"}), keys.check("k1", {"name": "padma"})])
    print("two admins update version 4:", two_admins())
    print("backoff delays:", delays())
    print("still calling v1:", old_callers(LOG))
