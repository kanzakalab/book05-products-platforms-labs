"""Chapter 3, new topic: margin per tenant from meter rows, and when a price review is due. All prices
are placeholders.

    python3 labs/ch03/margin.py
"""

from __future__ import annotations

TENANTS = {   # revenue, model cost, speech cost, storage cost, support hours in the month; taka
    "meghdut": {"revenue": 21_245, "model": 3_050, "speech": 4_100, "storage": 300, "support hours": 6},
    "nodi": {"revenue": 15_000, "model": 900, "speech": 0, "storage": 150, "support hours": 14},
    "export-client": {"revenue": 18_000, "model": 1_200, "speech": 0, "storage": 200, "support hours": 2},
}
HOUR = 900   # taka per support hour


def margin(t: dict, with_people: bool) -> float:
    cost = t["model"] + t["speech"] + t["storage"] + (t["support hours"] * HOUR if with_people else 0)
    return round((t["revenue"] - cost) / t["revenue"], 3)


def table() -> dict:
    return {n: (margin(t, False), margin(t, True)) for n, t in TENANTS.items()}


def review_due(monthly_tokens_per_question: list[int], priced_at: int, tolerance: float = 0.15, months: int = 2) -> int | None:
    """First month at which the ratio has been above the priced figure by more than `tolerance` for
    `months` months running."""
    run = 0
    for m, tokens in enumerate(monthly_tokens_per_question, 1):
        run = run + 1 if tokens > priced_at * (1 + tolerance) else 0
        if run >= months:
            return m
    return None


RATIO = [1500, 1520, 1790, 1510, 1760, 1810, 1900]


if __name__ == "__main__":
    for name, (cloud, full) in table().items():
        print(f"{name:<14} margin on services {cloud:.1%}   with support time {full:.1%}")
    print("price review due in month:", review_due(RATIO, 1500))
