"""Chapter 5, further experiments: Little's law, retries that add load, context that grows with the
conversation, priority for sessions mid-action, and a step cap.

    python3 labs/ch05/deeper.py
"""

from __future__ import annotations

import random


def little(arrivals_per_second: float, seconds_per_call: float) -> float:
    return round(arrivals_per_second * seconds_per_call, 1)


def retries(retry: bool, seconds: int = 300, capacity: int = 10, offered: int = 12, patience: int = 3) -> dict:
    """Each second `offered` new requests arrive and `capacity` are served. A user who waits longer than
    `patience` seconds gives up and, if `retry`, sends again while the old request stays queued."""
    queue, wasted, served = [], 0, 0
    for now in range(seconds):
        queue += [[now, False] for _ in range(offered)]
        if retry:
            for item in list(queue):
                if not item[1] and now - item[0] > patience:
                    item[1] = True                      # the caller has stopped listening
                    queue.append([now, False])
        for item in queue[:capacity]:
            wasted += item[1]
            served += not item[1]
        queue = queue[capacity:]
    return {"useful": served, "wasted": wasted, "still queued": len(queue)}


def tokens(turns: int, keep: int | None, system: int = 800, per_turn: int = 300, note: int = 150) -> int:
    """Input tokens over a conversation. With `keep`, older turns collapse into a short state note."""
    total = 0
    for t in range(1, turns + 1):
        history = t if keep is None else min(t, keep)
        total += system + history * per_turn + (note if keep is not None and t > keep else 0)
    return total


def priority(enabled: bool, n: int = 400, seed: int = 24) -> float:
    """Calls queue for one slot per second. One in ten belongs to a session mid-refund. Returns the mean
    wait of those."""
    rng = random.Random(seed)
    waiting = [(i // 3, rng.random() < 0.1) for i in range(n)]          # three arrive each second
    queue, waits, now, i = [], [], 0, 0
    while i < n or queue:
        while i < n and waiting[i][0] <= now:
            queue.append(waiting[i])
            i += 1
        if queue:
            pick = next((q for q in queue if enabled and q[1]), queue[0])
            queue.remove(pick)
            if pick[1]:
                waits.append(now - pick[0])
        now += 1
    return round(sum(waits) / len(waits), 1)


def step_cap(cap: int | None, sessions: int = 10_000, seed: int = 25) -> dict:
    """Most sessions need a few steps; one in a hundred loops for a long time."""
    rng = random.Random(seed)
    steps, handed = 0, 0
    for _ in range(sessions):
        need = rng.randint(200, 400) if rng.random() < 0.01 else rng.randint(2, 8)
        if cap is not None and need > cap:
            handed += 1
            need = cap
        steps += need
    return {"model steps": steps, "handed off": handed}


if __name__ == "__main__":
    print("calls in flight at 17 starts/s of 12.5 s:", little(17, 12.5))
    for retry in (False, True):
        print(f"retry={retry}:", retries(retry))
    for turns in (6, 20, 40):
        print(f"{turns} turns: all history {tokens(turns, None):,}  keep six {tokens(turns, 6):,}")
    print("mean wait mid-refund: first come", priority(False), "s; priority", priority(True), "s")
    for cap in (None, 20):
        print(f"step cap {cap}:", step_cap(cap))
