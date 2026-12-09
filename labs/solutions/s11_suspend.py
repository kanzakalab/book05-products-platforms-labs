"""Chapter 11, exercise 2: re-check an active tenant's changed fields and suspend on failure.

    python3 labs/solutions/s11_suspend.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch11.platform_api import FIXED, Platform  # noqa: E402


def change(p: Platform, spec: dict) -> str:
    for step in ("config", "golden set", "leakage suite"):
        problem = p.check(step, spec)
        if problem:
            p.tenants[spec["name"]]["status"] = "suspended"
            return f"suspended at {step}: {problem}"
    return "active"


def run() -> list[str]:
    p = Platform()
    p.apply(FIXED, "a")
    return [change(p, FIXED), change(p, {**FIXED, "leaks": 2})]


if __name__ == "__main__":
    for line in run():
        print(line)
