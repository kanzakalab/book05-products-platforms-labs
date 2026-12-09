"""Chapter 3, exercise 2: several model calls, one billed question.

    python3 labs/solutions/s03_questions.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch03.metering import Meter  # noqa: E402


def run() -> dict:
    m = Meter()
    for i, tokens in enumerate((900, 400, 250)):
        m.record({"id": f"c{i}", "tenant": "meghdut", "question": "q1", "tokens": tokens})
    return m.usage("meghdut")


if __name__ == "__main__":
    print(run())
