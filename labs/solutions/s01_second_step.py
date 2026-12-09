"""Chapter 1, exercise 3: what a second model step spends of the latency budget.

    python3 labs/solutions/s01_second_step.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def run(path: float = 3.93, budget: float = 5.0, step: float = 0.6) -> dict:
    headroom = round(budget - path, 2)
    return {"headroom before": headroom, "headroom after": round(headroom - step, 2),
            "share of headroom spent": round(step / headroom, 2)}


if __name__ == "__main__":
    print(run())
