"""A safety case for a warehouse camera that warns forklifts of people: miss rates by condition, a
second sensor, fail-safe behaviour, and claims that must each point to evidence. A teaching model
only; a real system needs a qualified safety engineer and the applicable standards.

    python3 labs/ch08/safety.py
"""

from __future__ import annotations

import random

MISS = {"day": 0.01, "night": 0.08, "dust": 0.20}        # camera misses a person (scripted, per approach)
SHARE = {"day": 0.70, "night": 0.20, "dust": 0.10}       # share of approaches in each condition
TAG_MISS = 0.05                                          # a worker's radio tag is absent or flat


def miss_rate(condition: str, tag: bool, n: int = 100_000, seed: int = 16) -> float:
    """Share of approaches where no sensor reports the person. The sensors fail independently here;
    that is an assumption the safety case has to defend."""
    rng = random.Random(f"{seed}|{condition}")
    missed = 0
    for _ in range(n):
        cam = rng.random() < MISS[condition]
        radio = rng.random() < TAG_MISS
        missed += cam and (radio if tag else True)
    return round(missed / n, 4)


def overall(tag: bool) -> float:
    return round(sum(SHARE[c] * miss_rate(c, tag) for c in SHARE), 4)


def decide(camera_ok: bool, camera_sees: bool, tag_near: bool) -> str:
    """Fail safe: a blind or silent camera slows the truck, it never says the way is clear."""
    if tag_near or (camera_ok and camera_sees):
        return "stop"
    if not camera_ok:
        return "walking pace"
    return "normal"


CLAIMS = [
    {"claim": "A person in the aisle is detected before the stopping distance", "evidence": ["miss-rate test by condition"]},
    {"claim": "Failures of camera and tag are independent", "evidence": []},
    {"claim": "Loss of the camera slows the truck", "evidence": ["fault injection: cable pulled"]},
    {"claim": "The system does not replace marked walkways or driver training", "evidence": ["site procedure"]},
]


def unsupported(claims: list[dict] = CLAIMS) -> list[str]:
    return [c["claim"] for c in claims if not c["evidence"]]


if __name__ == "__main__":
    for c in MISS:
        print(f"{c:<6} camera only {miss_rate(c, False):.4f}   camera and tag {miss_rate(c, True):.4f}")
    print("all    camera only", overall(False), "  camera and tag", overall(True))
    for args in ((True, False, False), (True, True, False), (False, False, False), (False, False, True)):
        print(f"camera ok={args[0]!s:<5} sees={args[1]!s:<5} tag={args[2]!s:<5} -> {decide(*args)}")
    print("claims without evidence:", unsupported())
