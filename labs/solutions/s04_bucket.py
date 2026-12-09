"""Chapter 4, exercise 2: a token bucket at the window's edge.

    python3 labs/solutions/s04_bucket.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.tenancy import TokenBucket  # noqa: E402


def run() -> int:
    bucket = TokenBucket(rate=40_000 / 60, burst=40_000)
    return sum(1000 for t in [59] * 40 + [60] * 40 if bucket.allow(t, 1000))


if __name__ == "__main__":
    print({"tokens admitted in two seconds": run()})
