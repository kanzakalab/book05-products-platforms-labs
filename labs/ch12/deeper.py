"""Chapter 12, further experiments: uncertain scores, a rising vendor price, how long an export takes,
and what switching models costs in evaluation. All figures are placeholders.

    python3 labs/ch12/deeper.py
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch12.decide import COSTS, OPTIONS, WEIGHTS  # noqa: E402


def uncertain(n: int = 5000, seed: int = 31) -> dict[str, float]:
    """Each score may be one point off either way."""
    rng = random.Random(seed)
    wins = dict.fromkeys(OPTIONS, 0)
    for _ in range(n):
        s = {o: sum(WEIGHTS[c] * min(5, max(1, v + rng.choice([-1, 0, 1]))) for c, v in row.items())
             for o, row in OPTIONS.items()}
        wins[max(s, key=s.get)] += 1
    return {o: round(v / n, 3) for o, v in wins.items()}


def rising(option: str, q: int, yearly: float, years: int = 3) -> int:
    c = COSTS[option]
    total = c["start"]
    for year in range(years):
        factor = (1 + yearly) ** year
        total += 12 * (c["month"] + c["per_k"] * q / 1000) * factor
    return round(total)


def export_hours(gigabytes: float, mb_per_second: float, rate_limited_rows: int, rows_per_minute: int) -> dict:
    return {"files": round(gigabytes * 1024 / mb_per_second / 3600, 1),
            "history through the API": round(rate_limited_rows / rows_per_minute / 60, 1)}


def switching(tenants: int, cases_each: int = 200, repeats: int = 20, taka_per_1k_calls: float = 250,
              prompt_days: int = 3) -> dict:
    calls = tenants * cases_each * repeats * 2          # old and new model
    return {"evaluation calls": calls, "evaluation taka": round(calls / 1000 * taka_per_1k_calls),
            "prompt and review days": tenants * prompt_days}


if __name__ == "__main__":
    print("wins when scores are a point uncertain:", uncertain())
    for yearly in (0.0, 0.2):
        print(f"buy at 500,000 a month, price rising {yearly:.0%} a year:", rising("buy", 500_000, yearly))
    print("export hours:", export_hours(120, 20, 4_000_000, 2000))
    for t in (2, 20):
        print(f"switching models with {t} tenants:", switching(t))
