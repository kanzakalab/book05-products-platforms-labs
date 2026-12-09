"""A Bangla voice pipeline's time to first audio: batch against streaming stages, the endpointing
trade-off, and barge-in. Stage times are seeded distributions, not measurements of any product.

    python3 labs/ch06/voice.py
"""

from __future__ import annotations

import random

# seconds: (median, spread). "full" waits for the whole output; "first" for the first usable piece.
STAGES = {"speech to text": {"full": (0.60, 0.15), "first": (0.15, 0.05)},
          "retrieval": {"full": (0.15, 0.05), "first": (0.15, 0.05)},
          "model": {"full": (1.80, 0.60), "first": (0.35, 0.10)},
          "text to speech": {"full": (0.70, 0.20), "first": (0.12, 0.04)}}


def sample(rng: random.Random, median: float, spread: float) -> float:
    return max(0.02, rng.gauss(median, spread))


def first_audio(mode: str, silence: float = 0.4, n: int = 2000, seed: int = 13) -> dict:
    """Seconds from the caller's last word to the first sound of the answer."""
    rng = random.Random(seed)
    kind = "full" if mode == "batch" else "first"

    def turn() -> float:
        t = {s: sample(rng, *STAGES[s][kind]) for s in STAGES}
        if mode != "overlap":
            return silence + sum(t.values())
        # transcribe and retrieve on the partial transcript while waiting out the silence
        return max(silence, t["speech to text"] + t["retrieval"]) + t["model"] + t["text to speech"]

    totals = sorted(turn() for _ in range(n))
    p = lambda q: round(totals[int(q * (n - 1))], 2)  # noqa: E731
    return {"p50": p(0.5), "p95": p(0.95), "under 1 s": round(sum(t < 1.0 for t in totals) / n, 3)}


def endpointing(silence: float, n: int = 5000, seed: int = 14) -> float:
    """Share of turns cut off: the caller paused mid-sentence for longer than the silence threshold."""
    rng = random.Random(seed)
    cut = 0
    for _ in range(n):
        pauses = [rng.expovariate(1 / 0.18) for _ in range(rng.randint(0, 4))]
        cut += any(p > silence for p in pauses)
    return round(cut / n, 3)


def barge_in(heard_after: float, sentences: list[str], seconds_each: float = 2.0) -> dict:
    """The caller starts speaking: stop playback, and record only what was actually heard."""
    heard = int(heard_after // seconds_each)
    return {"heard": sentences[:heard], "not heard": sentences[heard:]}


BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def confirm_amount(taka: int) -> str:
    """What the agent reads back before acting: the amount in Bangla digits with lakh grouping."""
    s = str(taka)
    head, tail = s[:-3], s[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(groups + [tail]).translate(BN_DIGITS)


if __name__ == "__main__":
    print("batch:    ", first_audio("batch"))
    print("streaming:", first_audio("stream"))
    print("overlap:  ", first_audio("overlap"))
    for silence in (0.2, 0.4, 0.7):
        print(f"silence {silence}: cut off {endpointing(silence):.1%}, p95 first audio "
              f"{first_audio('overlap', silence)['p95']} s")
    print("barge-in:", barge_in(4.5, ["s1", "s2", "s3", "s4"]))
    print("amount:", confirm_amount(150000))
