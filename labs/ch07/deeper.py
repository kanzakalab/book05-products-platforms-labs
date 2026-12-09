"""Chapter 7, further experiments: conflicts decided by version, retry backoff against a returning
network, storage eviction, and how many devices still hold a withdrawn document.

    python3 labs/ch07/deeper.py
"""

from __future__ import annotations

import random


def apply_edit(server: dict, edit: dict) -> str:
    """Accept an offline edit only if it was made against the version the server still has."""
    row = server[edit["id"]]
    if edit["base"] != row["version"]:
        return f"conflict: server has {row['value']!r}"
    row.update(value=edit["value"], version=row["version"] + 1)
    return "applied"


def conflicts() -> list[str]:
    server = {"price-rice": {"value": 70, "version": 3}}
    first = {"id": "price-rice", "base": 3, "value": 72}
    second = {"id": "price-rice", "base": 3, "value": 68}
    return [apply_edit(server, first), apply_edit(server, second)]


def reconnect(jitter: bool, devices: int = 3000, seed: int = 28) -> int:
    """The network returns for every device at once. Peak requests in any one second."""
    rng = random.Random(seed)
    seconds = [int(rng.uniform(0, 60)) if jitter else 0 for _ in range(devices)]
    return max(seconds.count(s) for s in set(seconds))


def evict(items: dict[str, tuple[int, int, bool]], limit: int) -> list[str]:
    """items: name -> (size KB, last used day, pinned). Evict the least recently used unpinned items
    until the rest fit."""
    size = sum(s for s, _, _ in items.values())
    gone = []
    for name in sorted((n for n in items if not items[n][2]), key=lambda n: items[n][1]):
        if size <= limit:
            break
        size -= items[name][0]
        gone.append(name)
    return gone


STORE = {"refund policy": (30, 2, True), "price list": (400, 40, True), "old offers": (500, 5, False),
         "manual": (900, 20, False), "catalogue photos": (2000, 39, False)}


def still_holding(days: int, shops: int = 5000, seed: int = 29) -> float:
    """Share of shops not yet synced `days` after a withdrawal. Most sync daily; some rarely."""
    rng = random.Random(seed)
    gaps = [rng.choices([1, 3, 10, 40], [70, 20, 7, 3])[0] for _ in range(shops)]
    return round(sum(rng.randrange(g) >= days for g in gaps) / shops, 4)


if __name__ == "__main__":
    print("two offline edits:", conflicts())
    print("peak requests in a second: no jitter", reconnect(False), " jitter over a minute", reconnect(True))
    print("evict to fit 2,000 KB:", evict(STORE, 2000))
    for d in (1, 3, 10):
        print(f"shops still holding the old copy after {d} days:", f"{still_holding(d):.1%}")
