"""Chapter 8, step 2: vests come off in dust, so the tag is absent four times as often there.

    python3 labs/solutions/s08_correlated.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch08.safety import MISS, TAG_MISS  # noqa: E402


def dust(tag_miss: float) -> float:
    """Exact probability that both miss in dust."""
    return round(MISS["dust"] * tag_miss, 4)


if __name__ == "__main__":
    print({"independent": dust(TAG_MISS), "vests off in dust": dust(4 * TAG_MISS)})
