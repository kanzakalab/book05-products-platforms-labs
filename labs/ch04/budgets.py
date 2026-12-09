"""Chapter 4, new topic: spend budgets that reserve before a call, and runaway detection.

    python3 labs/ch04/budgets.py
"""

from __future__ import annotations

import random


class Budget:
    """A tenant's spend cap for a period, in poisha. `reserve` holds the worst case before a call;
    `settle` replaces the hold with what the call really cost."""

    def __init__(self, cap: int):
        self.cap, self.spent, self.held = cap, 0, 0

    def reserve(self, worst: int) -> bool:
        if self.spent + self.held + worst > self.cap:
            return False
        self.held += worst
        return True

    def settle(self, worst: int, actual: int) -> None:
        self.held -= worst
        self.spent += actual


def concurrent(reserve_first: bool, calls: int = 100, cost: int = 30, worst: int = 40, cap: int = 1000) -> dict:
    """All calls start before any finishes, as parallel requests do."""
    b = Budget(cap)
    started = 0
    for _ in range(calls):
        if reserve_first:
            started += b.reserve(worst)
        elif b.spent < cap:                      # checks only what has already been spent
            started += 1
    for _ in range(started):
        b.settle(worst if reserve_first else 0, cost)
    return {"calls started": started, "spent": b.spent, "cap": cap}


def hourly(seed: int = 33) -> list[int]:
    """Two quiet days, then a loop starts at hour 40."""
    rng = random.Random(seed)
    day = [2] * 8 + [40] * 10 + [90] * 4 + [10] * 2
    use = [int(day[h % 24] * rng.uniform(0.8, 1.2)) for h in range(48)]
    return use[:40] + [u + 400 for u in use[40:]]


def runaway(use: list[int], factor: float = 3.0, floor: int = 30, same_hour: bool = True) -> int | None:
    """First hour that exceeds `factor` times its baseline: the same hour yesterday, or the previous hour."""
    for h in range(24, len(use)):
        base = use[h - 24] if same_hour else use[h - 1]
        if use[h] > floor and use[h] > factor * max(base, 1):
            return h
    return None


if __name__ == "__main__":
    print("check spent only:", concurrent(False))
    print("reserve first:   ", concurrent(True))
    use = hourly()
    print("alert against the previous hour, at hour:", runaway(use, same_hour=False))
    print("alert against the same hour yesterday, at hour:", runaway(use))
