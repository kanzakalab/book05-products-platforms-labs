"""Chapter 0, exercise 2: split the bill so that the shares add to the invoice.

    python3 labs/solutions/s00_split.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch00.second_customer import bill  # noqa: E402
from ch03.deeper import largest_remainder  # noqa: E402


def run() -> dict:
    b = bill()
    parts = largest_remainder(b["invoice poisha"], b["split"])
    return {"invoice": b["invoice poisha"], "rounded separately": sum(b["split"].values()), "exact": sum(parts.values())}


if __name__ == "__main__":
    print(run())
