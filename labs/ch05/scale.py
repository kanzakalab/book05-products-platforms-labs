"""A support agent at 1,000 concurrent sessions: a provider concurrency limit, admission control,
priorities, session state that survives a worker restart, and idempotent side effects.

    python3 labs/ch05/scale.py
"""

from __future__ import annotations

import heapq
import random
from collections import deque


def load_test(sessions: int = 1000, limit: int = 150, admit: int | None = None, seed: int = 12) -> dict:
    """Each session arrives within one minute and makes four model calls with the user's thinking time
    between them. The provider serves `limit` calls at once; the rest queue. With `admit`, a new session
    is turned away (to a person) while that many calls are already queued."""
    rng = random.Random(seed)
    events = []                                              # (time, order, kind, session)
    for s in range(sessions):
        heapq.heappush(events, (rng.uniform(0, 60), s, "want", s))
    left = {s: 4 for s in range(sessions)}
    queue, busy, waits, turned_away, order = deque(), 0, [], 0, sessions
    started = set()
    while events:
        t, _, kind, s = heapq.heappop(events)
        if kind == "want":
            if s not in started:
                if admit is not None and len(queue) >= admit:
                    turned_away += 1
                    continue
                started.add(s)
            queue.append((t, s))
        else:                                                # a call finished
            busy -= 1
            left[s] -= 1
            if left[s]:
                order += 1
                heapq.heappush(events, (t + rng.uniform(10, 30), order, "want", s))
        while queue and busy < limit:
            asked, who = queue.popleft()
            waits.append(t - asked)
            busy += 1
            order += 1
            heapq.heappush(events, (t + rng.uniform(15, 35) / 2, order, "done", who))
    waits.sort()
    return {"sessions": sessions, "served": len(started), "turned away": turned_away,
            "p50 wait": round(waits[len(waits) // 2], 1), "p95 wait": round(waits[int(0.95 * (len(waits) - 1))], 1)}


class Store:
    """Session checkpoints and the record of side effects, outside any worker."""

    def __init__(self):
        self.sessions, self.effects = {}, {}

    def once(self, key: str, action) -> str:
        if key not in self.effects:
            self.effects[key] = action()
        return self.effects[key]


STEPS = ["read ticket", "look up order", "issue refund", "write reply"]


class Crash(Exception):
    pass


def run_agent(session: str, store: Store, refunds: list[str], crash_after: str | None = None,
              idempotent: bool = True) -> None:
    done = store.sessions.get(session, 0)
    for i in range(done, len(STEPS)):
        step = STEPS[i]
        if step == "issue refund":
            def pay() -> str:
                refunds.append(session)
                return "ok"
            store.once(f"{session}:refund", pay) if idempotent else pay()
        if crash_after == step:
            raise Crash(step)                                 # after the effect, before the checkpoint
        store.sessions[session] = i + 1


def restart_test(idempotent: bool, sessions: int = 100) -> dict:
    """A deploy restarts the worker just after the refund call in every tenth session."""
    store, refunds = Store(), []
    for n in range(sessions):
        name = f"s{n:03d}"
        try:
            run_agent(name, store, refunds, "issue refund" if n % 10 == 0 else None, idempotent)
        except Crash:
            run_agent(name, store, refunds, None, idempotent)        # another worker resumes
    return {"sessions": sessions, "finished": sum(v == len(STEPS) for v in store.sessions.values()),
            "refunds sent": len(refunds), "paid twice": len(refunds) - len(set(refunds))}


if __name__ == "__main__":
    print("limit 150:           ", load_test(limit=150))
    print("limit 450:           ", load_test(limit=450))
    print("limit 150, admission:", load_test(limit=150, admit=50))
    print("restarts, no keys:  ", restart_test(False))
    print("restarts, with keys:", restart_test(True))
