"""Chapter 9, exercise 1: refuse rows older than the contract allows.

    python3 labs/solutions/s09_freshness.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def serve(rows: list[dict], today: int, max_age: int) -> list[str]:
    return [r["id"] for r in rows if today - r["built"] <= max_age]


def run() -> list[str]:
    return serve([{"id": "row-1", "built": 20}, {"id": "row-2", "built": 12}], today=21, max_age=2)


if __name__ == "__main__":
    print(run())
