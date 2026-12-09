"""Chapter 2, exercise 1: weights, and where an idle tenant's share goes.

    python3 labs/solutions/s02_idle_share.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.deeper import share  # noqa: E402


def run() -> dict:
    weights = {"ledgerline": 8, "meghdut": 4, "nodi": 2, "padma": 1}      # padma's 0.5, doubled to stay integral
    busy = {t: 500 for t in weights}
    return {"all busy": share(150, busy, weights, True),
            "ledgerline idle": share(150, {**busy, "ledgerline": 0}, weights, True)}


if __name__ == "__main__":
    for name, row in run().items():
        print(f"{name}: {row}")
