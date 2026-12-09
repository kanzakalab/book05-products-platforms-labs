"""Chapter 8, further experiments: stopping distance, false alarms against missed people, how much a
trial can prove, and a frozen camera.

    python3 labs/ch08/deeper.py
"""

from __future__ import annotations

import math


def stopping_distance(speed_kmh: float, latency_s: float, decel: float = 2.0) -> float:
    """Metres travelled from the moment a person is visible to the truck standing still."""
    v = speed_kmh / 3.6
    return round(v * latency_s + v * v / (2 * decel), 2)


def alarms(threshold: float) -> dict:
    """Detector scores as two normal curves (people higher than non-people). Share of people missed, and
    false alarms per shift of 2,000 passes with nobody there."""
    cdf = lambda x, mean, sd: 0.5 * (1 + math.erf((x - mean) / (sd * math.sqrt(2))))  # noqa: E731
    return {"people missed": round(cdf(threshold, 0.80, 0.10), 4),
            "false alarms per shift": round(2000 * (1 - cdf(threshold, 0.25, 0.15)), 1)}


def upper_bound(trials: int, failures: int = 0, confidence: float = 0.95) -> float:
    """The miss rate a trial with no failures cannot rule out (the rule of three, exactly)."""
    assert failures == 0, "only the zero-failure case"
    return 1 - (1 - confidence) ** (1 / trials)


def trials_needed(max_rate: float, confidence: float = 0.95) -> int:
    """Failure-free trials needed to claim the miss rate is below `max_rate`."""
    return math.ceil(math.log(1 - confidence) / math.log(1 - max_rate))


def frozen(frames: list[tuple[float, str]], now: float, max_age: float = 0.2, repeats: int = 3) -> bool:
    """A camera is unhealthy if its last frame is old, or the last few frames are identical."""
    if not frames or now - frames[-1][0] > max_age:
        return True
    last = [h for _, h in frames[-repeats:]]
    return len(last) == repeats and len(set(last)) == 1


if __name__ == "__main__":
    for speed, latency in ((5, 0.2), (10, 0.2), (10, 1.0), (15, 0.5)):
        print(f"{speed:>2} km/h, {latency} s to detect: {stopping_distance(speed, latency)} m")
    for t in (0.4, 0.55, 0.7):
        print(f"threshold {t}:", alarms(t))
    print("no misses in 100 trials rules out only rates above", f"{upper_bound(100):.1%}")
    print("trials needed to claim under 1%:", trials_needed(0.01), " under 0.1%:", trials_needed(0.001))
    print("frozen camera:", frozen([(0.0, "a"), (0.05, "a"), (0.1, "a")], 0.12))
