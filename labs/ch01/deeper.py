"""Chapter 1, further experiments: availability of components in series and with a fallback, how
percentiles add, blast radius from a dependency graph, and fan-out.

    python3 labs/ch01/deeper.py
"""

from __future__ import annotations

import random


def series(*availability: float) -> float:
    """Every component is needed."""
    out = 1.0
    for a in availability:
        out *= a
    return round(out, 5)


def parallel(*availability: float) -> float:
    """Any one is enough, if they fail independently."""
    down = 1.0
    for a in availability:
        down *= 1 - a
    return round(1 - down, 5)


def percentile_sum(n: int = 100_000, seed: int = 32) -> dict:
    """Sum of three stages' p95s against the p95 of the sum, for independent stages."""
    rng = random.Random(seed)
    stages = [[rng.lognormvariate(mu, 0.5) for _ in range(n)] for mu in (-1.6, 0.6, -2.0)]
    p95 = lambda xs: round(sorted(xs)[int(0.95 * len(xs))], 2)  # noqa: E731
    return {"sum of p95s": round(sum(p95(s) for s in stages), 2), "p95 of the sum": p95([sum(t) for t in zip(*stages)])}


DEPENDS = {"chat widget": ["support agent"], "phone desk tool": ["support agent"],
           "support agent": ["retriever", "gateway"], "finance agent": ["gateway"],
           "retriever": ["search index"], "gateway": ["provider"], "metering": ["queue"]}


def blast_radius(failed: str) -> list[str]:
    """Everything that depends, directly or not, on the failed component."""
    hit = {failed}
    while True:
        more = {c for c, deps in DEPENDS.items() if c not in hit and hit & set(deps)}
        if not more:
            return sorted(hit - {failed})
        hit |= more


def fanout(calls: int, p_slow: float = 0.01) -> float:
    """Chance that a request making `calls` independent calls waits for at least one slow one."""
    return round(1 - (1 - p_slow) ** calls, 3)


if __name__ == "__main__":
    print("agent, retriever, provider at 99.9, 99.9, 99.5:", series(0.999, 0.999, 0.995))
    print("two providers at 99.5:", parallel(0.995, 0.995), "-> path:", series(0.999, 0.999, parallel(0.995, 0.995)))
    print("percentiles:", percentile_sum())
    for part in ("provider", "search index", "queue"):
        print(f"if {part} fails:", blast_radius(part))
    print("share of requests with a slow call:", {n: fanout(n) for n in (1, 5, 20)})
