"""Build, buy, or wrap: weighted scores with a sensitivity check, cost over three years, and the cost
of leaving. All weights, scores, and prices are placeholders.

    python3 labs/ch12/decide.py
"""

from __future__ import annotations

import random

WEIGHTS = {"fit": 0.30, "control of data": 0.25, "time to ship": 0.20, "cost": 0.15, "ease of exit": 0.10}
OPTIONS = {                                    # scores from 1 to 5, agreed in the review
    "build": {"fit": 5, "control of data": 5, "time to ship": 2, "cost": 2, "ease of exit": 5},
    "buy": {"fit": 3, "control of data": 2, "time to ship": 5, "cost": 3, "ease of exit": 2},
    "wrap": {"fit": 4, "control of data": 4, "time to ship": 4, "cost": 4, "ease of exit": 4},
}
COSTS = {                       # thousands of BDT: to start, per month, per 1,000 questions, to leave
    "build": {"start": 3600, "month": 180, "per_k": 0.20, "exit": 300},
    "buy": {"start": 200, "month": 60, "per_k": 1.60, "exit": 2400},
    "wrap": {"start": 900, "month": 100, "per_k": 0.60, "exit": 600},
}


def scores(weights: dict = WEIGHTS) -> dict[str, float]:
    return {o: round(sum(weights[c] * s[c] for c in weights), 3) for o, s in OPTIONS.items()}


def best(weights: dict = WEIGHTS) -> str:
    s = scores(weights)
    return max(s, key=s.get)


def sensitivity(n: int = 5000, spread: float = 0.5, seed: int = 17) -> dict[str, float]:
    """Vary every weight by up to half its value: how often does each option still win?"""
    rng = random.Random(seed)
    wins = dict.fromkeys(OPTIONS, 0)
    for _ in range(n):
        w = {c: v * rng.uniform(1 - spread, 1 + spread) for c, v in WEIGHTS.items()}
        wins[best(w)] += 1
    return {o: round(v / n, 3) for o, v in wins.items()}


def cost(option: str, questions_per_month: int, months: int = 36, leave: bool = False) -> int:
    c = COSTS[option]
    total = c["start"] + months * (c["month"] + c["per_k"] * questions_per_month / 1000)
    return round(total + (c["exit"] if leave else 0))


def cheapest(questions_per_month: int, leave: bool = False) -> str:
    return min(COSTS, key=lambda o: cost(o, questions_per_month, leave=leave))


def conforms(adapter) -> bool:
    """The test every provider adapter must pass, so that replacing one is a known task."""
    got = adapter("ping", 5)
    return isinstance(got, dict) and set(got) == {"text", "tokens"} and got["tokens"] <= 5


if __name__ == "__main__":
    print("scores:", scores())
    print("wins when weights vary by half:", sensitivity())
    for q in (50_000, 500_000, 2_000_000):
        print(f"{q:>9,} questions a month: " + ", ".join(f"{o} {cost(o, q):,}" for o in COSTS)
              + f" | cheapest {cheapest(q)}, with exit {cheapest(q, True)}")
