"""Chapter 5, exercise 2: a step cap, and how many sessions it hands off.

    python3 labs/solutions/s05_cap.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch05.deeper import step_cap  # noqa: E402


def run() -> dict:
    return {cap: step_cap(cap) for cap in (3, 8, 20)}


if __name__ == "__main__":
    for cap, row in run().items():
        print(f"cap {cap}: {row}")
