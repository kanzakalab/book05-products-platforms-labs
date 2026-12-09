"""Chapter 13, further experiments: what zero findings can claim, the SLO budget per tenant, and a
monthly report built from the checks.

    python3 labs/ch13/deeper.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.tenancy import Platform, leakage_suite  # noqa: E402
from ch09.deeper import uncovered  # noqa: E402


def budget_minutes(slo: float, days: int = 30) -> float:
    return round(days * 24 * 60 * (1 - slo), 1)


def burn(outages: dict[str, int], slo: float = 0.999) -> dict[str, str]:
    allowed = budget_minutes(slo)
    return {tenant: f"{minutes / allowed:.0%} of budget" for tenant, minutes in outages.items()}


def report(tenant: str) -> list[str]:
    suite = leakage_suite(Platform())
    return [f"Tenant: {tenant}",
            f"Leakage: {suite['leaks']} found in {suite['probes']} probes on {len(Platform().stores)} stores",
            f"Not probed: {', '.join(uncovered())}"]


if __name__ == "__main__":
    for slo in (0.99, 0.999):
        print(f"SLO {slo:.1%} allows {budget_minutes(slo)} minutes a month")
    print(burn({"meghdut": 31, "nodi": 4}))
    print("\n".join(report("meghdut")))
