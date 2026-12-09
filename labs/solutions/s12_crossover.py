"""Chapter 12, step 3: the monthly volume at which buying stops being cheapest.

    python3 labs/solutions/s12_crossover.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch12.decide import cheapest  # noqa: E402


def crossover(leave: bool, step: int = 1000) -> int:
    q = step
    while cheapest(q, leave) == "buy":
        q += step
    return q


if __name__ == "__main__":
    print({"without exit": crossover(False), "with exit": crossover(True)})
