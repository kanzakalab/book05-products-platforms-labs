"""Chapter 13, new topic: how often a harmless release is blocked as tenants and language slices
multiply, and what corrections cost in missed regressions.

    python3 labs/ch13/gates.py
"""

from __future__ import annotations

import random
from statistics import NormalDist


def blocked(slices: int, alpha: float, drop: float = 0.0, cases: int = 200, runs: int = 4000, seed: int = 34) -> float:
    """Share of releases blocked. Each slice compares old and new scores on `cases` cases; a slice blocks
    when its difference is significantly negative at one-sided level `alpha`. With `drop`, slice 0 really
    is worse by that much, and only a block from that slice counts as catching it."""
    rng = random.Random(seed)
    se = (2 * 0.9 * 0.1 / cases) ** 0.5
    limit = NormalDist().inv_cdf(alpha) * se
    hits = 0
    for _ in range(runs):
        diffs = [rng.gauss(-drop if s == 0 else 0.0, se) for s in range(slices)]
        hits += diffs[0] < limit if drop else any(d < limit for d in diffs)
    return round(hits / runs, 3)


def table(tenants=(1, 3, 10, 30), alpha: float = 0.05) -> list[dict]:
    out = []
    for t in tenants:
        n = 3 * t                                    # three language slices each
        out.append({"tenants": t, "harmless blocked": blocked(n, alpha),
                    "corrected": blocked(n, alpha / n),
                    "caught 8-point drop": blocked(n, alpha, 0.08),
                    "caught, corrected": blocked(n, alpha / n, 0.08)})
    return out


if __name__ == "__main__":
    for row in table():
        print(f"{row['tenants']:>2} tenants: harmless blocked {row['harmless blocked']:.1%}, corrected "
              f"{row['corrected']:.1%} | 8-point drop caught {row['caught 8-point drop']:.1%}, corrected "
              f"{row['caught, corrected']:.1%}")
