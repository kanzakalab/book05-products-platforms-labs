"""Chapter 6, further experiments: adaptive endpointing, wasted work from overlapping, word error rate
with numbers apart, filler phrases, and the cost of a spoken minute.

    python3 labs/ch06/deeper.py
"""

from __future__ import annotations

import random


def turns(n: int = 5000, seed: int = 26) -> list[tuple[bool, list[float]]]:
    """(is the caller dictating a number?, the pauses inside the turn). Dictation pauses longer."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        number = rng.random() < 0.3
        mean = 0.35 if number else 0.12
        out.append((number, [rng.expovariate(1 / mean) for _ in range(rng.randint(0, 4))]))
    return out


def threshold_policy(short: float, long: float) -> dict:
    """Use `long` while a number is being dictated and `short` otherwise."""
    cut = waited = 0.0
    data = turns()
    for number, pauses in data:
        limit = long if number else short
        cut += any(p > limit for p in pauses)
        waited += limit
    return {"cut off": round(cut / len(data), 3), "mean silence waited": round(waited / len(data), 2)}


def wasted_retrievals(silence: float) -> float:
    """Retrievals started on a pause that turned out not to end the turn, per turn. Work starts after
    0.15 s of silence."""
    data = turns()
    return round(sum(sum(0.15 < p < silence for p in pauses) for _, pauses in data) / len(data), 3)


def errors(ref: list[str], hyp: list[str]) -> int:
    """Word-level edit distance."""
    row = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        prev, row[0] = row[0], i
        for j, h in enumerate(hyp, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (r != h))
    return row[-1]


SAMPLES = [("refund invoice 4521 for 1500 taka", "refund invoice 4521 for 1500 taka"),
           ("can this customer return the shirt", "can this customer return the shirt"),
           ("invoice 8815 shows 950 taka", "invoice 8850 shows 950 taka"),
           ("the receipt is from last week", "the receipt is from last week"),
           ("send 250 taka back by bkash", "send 215 taka back by bkash"),
           ("the box was damaged on arrival", "the box was damage on arrival")]


def error_rates() -> dict:
    words = bad = numbers = bad_numbers = 0
    for ref, hyp in SAMPLES:
        r, h = ref.split(), hyp.split()
        words += len(r)
        bad += errors(r, h)
        for a, b in zip(r, h):
            if a.isdigit():
                numbers += 1
                bad_numbers += a != b
    return {"word error rate": round(bad / words, 3), "number error rate": round(bad_numbers / numbers, 3)}


def filler(threshold: float, n: int = 5000, seed: int = 27) -> float:
    """Share of turns that would play an acknowledgement, if lookups are usually quick and sometimes slow."""
    rng = random.Random(seed)
    times = [rng.uniform(0.5, 1.1) if rng.random() < 0.85 else rng.uniform(2, 5) for _ in range(n)]
    return round(sum(t > threshold for t in times) / n, 3)


def cost_per_call(minutes: float = 2.0, stt: int = 90, tts: int = 120, model: int = 25, turns_per_minute: int = 4) -> dict:
    """Poisha per call: speech in and out are per minute, the model per turn. Placeholder prices."""
    parts = {"speech to text": round(minutes * stt), "text to speech": round(minutes * 0.5 * tts),
             "model": round(minutes * turns_per_minute * model)}
    return {**parts, "total": sum(parts.values())}


if __name__ == "__main__":
    for short, long in ((0.4, 0.4), (0.3, 1.0), (0.7, 0.7)):
        print(f"silence {short} / numbers {long}:", threshold_policy(short, long))
    for s in (0.4, 0.7):
        print(f"wasted retrievals per turn at {s} s:", wasted_retrievals(s))
    print("recognition:", error_rates())
    print("filler played: after 1.0 s", filler(1.0), " after 1.5 s", filler(1.5))
    print("two-minute call, poisha:", cost_per_call())
