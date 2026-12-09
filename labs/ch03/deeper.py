"""Chapter 3, further experiments: pricing by question under a language mix, splitting a bill with
largest remainders, a mid-month plan change, and quota alerts.

    python3 labs/ch03/deeper.py
"""

from __future__ import annotations

import random

PRICE_PER_1K = 12
# Tokens per question: the English range, scaled by ratios measured with a real tokenizer (qwen2.5's) on parallel
# questions: Bangla 3.62 times English, Banglish 1.05 (labs/real/run_token_mix.py). Your provider's tokenizer differs.
TOKENS = {"english": (700, 1300), "bangla": (2534, 4706), "banglish": (735, 1365)}


def cost_per_question(mix: dict[str, float], n: int = 20_000, seed: int = 21) -> float:
    """Mean model cost of a question, in poisha, for a tenant's language mix."""
    rng = random.Random(seed)
    total = 0
    for _ in range(n):
        language = rng.choices(list(mix), list(mix.values()))[0]
        total += rng.randint(*TOKENS[language])
    return round(total * PRICE_PER_1K / 1000 / n, 2)


MIXES = {"priced on (mostly English)": {"english": 0.8, "bangla": 0.1, "banglish": 0.1},
         "ledgerline": {"english": 0.4, "bangla": 0.4, "banglish": 0.2},
         "meghdut": {"english": 0.02, "bangla": 0.93, "banglish": 0.05}}


def margins(price: float = 40.0) -> dict:
    """Share of a per-question price left after model cost."""
    return {name: (cost_per_question(mix), round(1 - cost_per_question(mix) / price, 3)) for name, mix in MIXES.items()}


def largest_remainder(total: int, weights: dict[str, int]) -> dict[str, int]:
    """Split an integer total by weights so that the parts add up to it exactly."""
    whole = sum(weights.values())
    parts = {k: total * w // whole for k, w in weights.items()}
    rest = sorted(weights, key=lambda k: (-(total * weights[k] % whole), k))
    for k in rest[:total - sum(parts.values())]:
        parts[k] += 1
    return parts


def split_check() -> dict:
    tokens = {"ledgerline": 3_401_117, "meghdut": 3_398_902, "unknown": 1_211_450}
    total = sum(tokens.values()) * PRICE_PER_1K // 1000
    naive = {k: v * PRICE_PER_1K // 1000 for k, v in tokens.items()}
    exact = largest_remainder(total, tokens)
    return {"bill": total, "rounded separately": sum(naive.values()), "largest remainder": sum(exact.values())}


def prorate(old_fee: int, new_fee: int, day: int, days: int = 30) -> int:
    """Plan fee for a month with a change on `day` (the new plan applies from that day), half up."""
    numerator = old_fee * (day - 1) + new_fee * (days - day + 1)
    return (2 * numerator + days) // (2 * days)


def alerts(daily: list[int], quota: int = 10_000, days: int = 30) -> list[tuple[int, str]]:
    """Day on which each alert first fires: projected to exceed, 80% used, 100% used."""
    fired, used = {}, 0
    for day, n in enumerate(daily, 1):
        used += n
        if day >= 7 and used * days / day > quota:
            fired.setdefault("projected over quota", day)
        if used >= quota * 0.8:
            fired.setdefault("80% used", day)
        if used >= quota:
            fired.setdefault("quota used", day)
    return sorted(((d, k) for k, d in fired.items()))


def busy_month(seed: int = 22) -> list[int]:
    rng = random.Random(seed)
    return [rng.randint(300, 420) if d < 20 else rng.randint(500, 700) for d in range(30)]


if __name__ == "__main__":
    for name, (cost, margin) in margins().items():
        print(f"{name:<28} cost {cost:>6} poisha  margin {margin:.1%}")
    print("split:", split_check())
    print("upgrade on day 11:", prorate(1_500_000, 2_400_000, 11), "downgrade:", prorate(2_400_000, 1_500_000, 11))
    print("alerts:", alerts(busy_month()))
