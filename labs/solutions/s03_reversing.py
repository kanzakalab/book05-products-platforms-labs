"""Chapter 3, exercise 1: a reversing event cancels an earlier one; nothing is edited or deleted.

    python3 labs/solutions/s03_reversing.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch03.metering import Meter  # noqa: E402


def billable(m: Meter) -> int:
    reversed_ids = {r["reverses"] for r in m.rows if "reverses" in r}
    return len({r["question"] for r in m.rows if "reverses" not in r and r["id"] not in reversed_ids})


def run() -> dict:
    m = Meter()
    for i in range(3):
        m.record({"id": f"c{i}", "tenant": "meghdut", "question": f"q{i}", "tokens": 100})
    reversal = {"id": "rev-c1", "tenant": "meghdut", "reverses": "c1", "question": "q1", "tokens": 0}
    m.record(reversal)
    m.record(reversal)                                   # delivered twice
    return {"rows": len(m.rows), "billable questions": billable(m)}


if __name__ == "__main__":
    print(run())
