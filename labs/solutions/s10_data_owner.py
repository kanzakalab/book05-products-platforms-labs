"""Chapter 10, exercise 3: tenant data needs the data owner's approval.

    python3 labs/solutions/s10_data_owner.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch10.registry import SERVERS, vet  # noqa: E402

TENANT_DATA = {"orders", "invoices"}


def vet_data(entry: dict) -> list[str]:
    needs = sorted(set(entry.get("reads", [])) & TENANT_DATA)
    missing = [f"no data-owner approval for {d}" for d in needs if d not in entry.get("approved", [])]
    return vet(entry) + missing


def run() -> list[str]:
    return vet_data({**SERVERS["orders"], "reads": ["orders"]}) + vet_data(
        {**SERVERS["orders"], "reads": ["orders"], "approved": ["orders"]})


if __name__ == "__main__":
    print(run())
