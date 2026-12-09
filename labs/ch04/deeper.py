"""Chapter 4, further experiments: window limits at the boundary, hedged requests, retries that
multiply load, and what a similarity cache would have served.

    python3 labs/ch04/deeper.py
"""

from __future__ import annotations

import random


def fixed_window(times: list[int], tokens: int, limit: int) -> int:
    used, admitted = {}, 0
    for t in times:
        if used.get(t // 60, 0) + tokens <= limit:
            used[t // 60] = used.get(t // 60, 0) + tokens
            admitted += tokens
    return admitted


def sliding_window(times: list[int], tokens: int, limit: int) -> int:
    log, admitted = [], 0
    for t in times:
        log = [(s, n) for s, n in log if s > t - 60]
        if sum(n for _, n in log) + tokens <= limit:
            log.append((t, tokens))
            admitted += tokens
    return admitted


def boundary() -> dict:
    """80 requests of 1,000 tokens, half at second 59 and half at second 60, limit 40,000 a minute."""
    times = [59] * 40 + [60] * 40
    return {"fixed": fixed_window(times, 1000, 40_000), "sliding": sliding_window(times, 1000, 40_000)}


def latency(rng: random.Random) -> float:
    """Most calls take about a second; one in twenty-five stalls."""
    return rng.uniform(6, 12) if rng.random() < 0.04 else rng.uniform(0.6, 1.8)


def hedged(after: float | None, n: int = 20_000, seed: int = 23) -> dict:
    """Send a second copy if the first has not answered after `after` seconds; take the first reply."""
    rng = random.Random(seed)
    out, calls = [], 0
    for _ in range(n):
        first = latency(rng)
        calls += 1
        if after is not None and first > after:
            calls += 1
            first = min(first, after + latency(rng))
        out.append(first)
    out.sort()
    return {"p50": round(out[n // 2], 2), "p99": round(out[int(n * 0.99)], 2), "calls per request": round(calls / n, 3)}


def retry_load(layers: int, attempts: int = 3) -> int:
    """Calls reaching a dead provider for one user request when each layer retries."""
    return attempts ** layers


def jaccard(a: str, b: str) -> float:
    x, y = set(a.lower().split()), set(b.lower().split())
    return len(x & y) / len(x | y)


PAIRS = [("can I return this item", "can I not return this item", False),
         ("refund for annual plan", "refund for monthly plan", False),
         ("refund window for annual plan", "annual plan refund window", True),
         ("how many days for bKash refund", "how many days for Nagad refund", False),
         ("do loyalty points expire", "do loyalty points ever expire", True)]


def semantic_cache(threshold: float) -> dict:
    served = [(same, jaccard(a, b) >= threshold) for a, b, same in PAIRS]
    return {"right hits": sum(1 for same, hit in served if same and hit),
            "wrong answers served": sum(1 for same, hit in served if hit and not same)}


if __name__ == "__main__":
    print("window boundary:", boundary())
    for after in (None, 3.0, 2.0):
        print(f"hedge after {after}:", hedged(after))
    print("calls to a dead provider per request, by retrying layers:", [retry_load(n) for n in (1, 2, 3)])
    for t in (0.6, 0.7, 0.9):
        print(f"similarity >= {t}:", semantic_cache(t))
