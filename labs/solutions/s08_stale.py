"""Chapter 8, exercise 3: evidence older than the last model change no longer supports a claim.

    python3 labs/solutions/s08_stale.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

CLAIMS = [("detects people before stopping distance", "Meghdut safety engineer", 10),
          ("loss of camera slows the truck", "Meghdut safety engineer", 40),
          ("failures are independent", "Ledgerline", None)]


def failing(model_changed_day: int) -> list[str]:
    return [c for c, _, tested in CLAIMS if tested is None or tested < model_changed_day]


if __name__ == "__main__":
    print(failing(30))
