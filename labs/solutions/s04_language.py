"""Chapter 4, exercise 1: hand Banglish off instead of failing over.

    python3 labs/solutions/s04_language.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch04.gateway import Gateway, Provider  # noqa: E402

UNGATED = {("secondary", "banglish")}           # provider and language pairs that failed the quality gate


def complete(g: Gateway, tenant: str, prompt: str, language: str, now: int) -> str:
    rule = g.policy[tenant]
    allowed = [p for p in rule["providers"] if (p, language) not in UNGATED]
    only = Gateway(list(g.providers.values()), {tenant: {**rule, "providers": allowed}})
    only.breakers = g.breakers
    return only.complete(tenant, prompt, 800, now)[0]


def run() -> dict:
    g = Gateway([Provider("primary", (0, 100)), Provider("secondary")])
    return {language: complete(g, "meghdut", f"q {language}", language, 1) for language in ("bangla", "banglish")}


if __name__ == "__main__":
    print(run())
