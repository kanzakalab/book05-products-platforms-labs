"""Chapter 13, exercise 2: make the gate name what Nodi still lacks.

    python3 labs/solutions/s13_nodi.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.tenancy import REQUIRED, resolve  # noqa: E402


def lacking(tenants: list[str]) -> dict[str, list[str]]:
    return {t: missing for t in tenants if (missing := [k for k in REQUIRED if resolve(t)[k] is None])}


if __name__ == "__main__":
    print(lacking(["ledgerline", "meghdut", "nodi"]))
