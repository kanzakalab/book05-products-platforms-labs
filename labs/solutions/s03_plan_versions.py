"""Chapter 3, exercise 3: rate an old month with the plan then in force.

    python3 labs/solutions/s03_plan_versions.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

PLANS = [(1, 3, 1_500_000, 10_000, 180), (4, 12, 2_400_000, 20_000, 150)]   # months from, to, fee, included, extra


def rate(month: int, questions: int) -> int:
    fee, included, extra = next((f, i, e) for a, b, f, i, e in PLANS if a <= month <= b)
    return fee + max(0, questions - included) * extra


if __name__ == "__main__":
    print({"month 2": rate(2, 12_000), "month 5": rate(5, 12_000)})
