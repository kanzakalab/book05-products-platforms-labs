"""An AI gateway: one chokepoint for every model call, with policy, per-tenant token limits, a
tenant-keyed cache, failover with a circuit breaker, and a usage event for every call.

    python3 labs/ch04/gateway.py
"""

from __future__ import annotations

import random
from collections import Counter

POLICY = {                       # which providers may receive each tenant's prompts, and tokens per minute
    "ledgerline": {"providers": ["primary", "secondary"], "tpm": 60_000},
    "meghdut": {"providers": ["primary", "secondary"], "tpm": 40_000},
    "bank-prospect": {"providers": ["primary"], "tpm": 20_000},
}


class Provider:
    def __init__(self, name: str, outage: tuple[int, int] = (0, 0)):
        self.name, self.outage, self.calls = name, outage, 0

    def call(self, now: int, prompt: str) -> str:
        self.calls += 1
        if self.outage[0] <= now < self.outage[1]:
            raise TimeoutError(self.name)
        return f"{self.name}:{prompt}"


class Breaker:
    """Opens after `threshold` failures in a row; lets one probe through after `cooldown` seconds."""

    def __init__(self, threshold: int = 3, cooldown: int = 30):
        self.threshold, self.cooldown, self.failures, self.opened = threshold, cooldown, 0, None

    def allow(self, now: int) -> bool:
        return self.opened is None or now - self.opened >= self.cooldown

    def record(self, now: int, ok: bool) -> None:
        if ok:
            self.failures, self.opened = 0, None
            return
        self.failures += 1
        if self.failures >= self.threshold:
            self.opened = now


class Gateway:
    def __init__(self, providers: list[Provider], policy: dict = POLICY):
        self.providers = {p.name: p for p in providers}
        self.policy, self.breakers = policy, {p.name: Breaker() for p in providers}
        self.cache, self.window, self.events = {}, Counter(), []

    def complete(self, tenant: str, prompt: str, tokens: int, now: int, prompt_version: str = "2.2",
                 call_id: str = "") -> tuple[str, str | None]:
        rule = self.policy.get(tenant)
        if rule is None:
            return "refused: unknown tenant", None
        key = (tenant, prompt_version, prompt)
        if key in self.cache:
            return "cache", self.cache[key]
        minute = (tenant, now // 60)
        if self.window[minute] + tokens > rule["tpm"]:
            return "refused: rate limit", None
        self.window[minute] += tokens
        for name in rule["providers"]:
            breaker = self.breakers[name]
            if not breaker.allow(now):
                continue
            try:
                answer = self.providers[name].call(now, prompt)
            except TimeoutError:
                breaker.record(now, False)
                continue
            breaker.record(now, True)
            self.cache[key] = answer
            self.events.append({"id": call_id or f"{tenant}-{now}-{len(self.events)}", "tenant": tenant,
                                "provider": name, "tokens": tokens})
            return name, answer
        return "handoff", None


def traffic(seed: int = 11) -> list[tuple[int, str, str, int]]:
    """One request a second for twenty minutes, from three tenants."""
    rng = random.Random(seed)
    return [(t, rng.choices(list(POLICY), [5, 4, 1])[0], f"question {rng.randint(1, 4000)}",
             rng.randint(600, 1200)) for t in range(1200)]


def outage_run(failover: bool) -> dict:
    """The primary provider is down from minute five to minute ten."""
    primary, secondary = Provider("primary", (300, 600)), Provider("secondary")
    policy = POLICY if failover else {t: {**r, "providers": ["primary"]} for t, r in POLICY.items()}
    g = Gateway([primary, secondary], policy)
    results = Counter()
    per_tenant = Counter()
    for now, tenant, prompt, tokens in traffic():
        how, answer = g.complete(tenant, prompt, tokens, now)
        results["answered" if answer else how] += 1
        if how == "handoff":
            per_tenant[tenant] += 1
    return {"results": dict(sorted(results.items())), "handoffs by tenant": dict(sorted(per_tenant.items())),
            "failed primary calls": primary.calls - sum(e["provider"] == "primary" for e in g.events),
            "secondary calls": secondary.calls}


def burst() -> dict:
    """A tenant sends 100 requests of 1,000 tokens in one minute against a 40,000 token limit, while
    another tenant keeps asking."""
    g = Gateway([Provider("primary"), Provider("secondary")])
    mine = Counter(g.complete("meghdut", f"batch {i}", 1000, 0)[0] for i in range(100))
    other = g.complete("ledgerline", "one question", 1000, 0)[0]
    return {"meghdut": dict(mine), "ledgerline": other}


def cache_check() -> dict:
    g = Gateway([Provider("primary"), Provider("secondary")])
    first = g.complete("ledgerline", "refund days", 800, 0)[0]
    same = g.complete("ledgerline", "refund days", 800, 1)[0]
    other_tenant = g.complete("meghdut", "refund days", 800, 2)[0]
    new_prompt = g.complete("ledgerline", "refund days", 800, 3, prompt_version="2.3")[0]
    return {"first": first, "repeat": same, "same words, other tenant": other_tenant,
            "after a prompt change": new_prompt}


if __name__ == "__main__":
    for name, failover in (("one provider", False), ("failover where policy allows", True)):
        print(f"{name}: {outage_run(failover)}")
    print("burst:", burst())
    print("cache:", cache_check())
