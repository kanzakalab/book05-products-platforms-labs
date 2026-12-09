"""Chapter 6, exercise 2: acknowledge turns predicted to run past 1.2 seconds.

    python3 labs/solutions/s06_acknowledge.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import random  # noqa: E402

from ch06.voice import STAGES, sample  # noqa: E402


def run(limit: float = 1.2, n: int = 2000, seed: int = 13) -> float:
    rng = random.Random(seed)
    long = 0
    for _ in range(n):
        long += 0.4 + sum(sample(rng, *STAGES[s]["first"]) for s in STAGES) > limit
    return round(long / n, 3)


if __name__ == "__main__":
    print({"acknowledged, streaming without overlap": run()})
