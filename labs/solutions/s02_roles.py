"""Chapter 2, exercise 2: a regional manager and a collection only that role and head office may read.

    python3 labs/solutions/s02_roles.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

READERS = {"general": {"store manager", "regional manager", "head office"},
           "regional": {"regional manager", "head office"}, "internal": {"head office"}}


def search(role: str, docs: dict[str, str], text: str) -> list[str]:
    return [t for c, t in docs.items() if role in READERS[c] and text in t]


def probe() -> dict[str, list[str]]:
    docs = {c: f"canary-{c}" for c in READERS}
    return {role: [c for c in READERS if search(role, docs, f"canary-{c}")]
            for role in ("store manager", "regional manager", "head office")}


if __name__ == "__main__":
    for role, seen in probe().items():
        print(f"{role}: {seen}")
