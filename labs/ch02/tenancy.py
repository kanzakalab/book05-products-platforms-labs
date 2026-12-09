"""Multi-tenant PolicyDesk at a larger scale: filtering before or after retrieval, a leakage suite across
every path, weighted fair shares, and per-tenant configuration with defaults.

    python3 labs/ch02/tenancy.py
"""

from __future__ import annotations

import heapq
import math
import random
import re
from collections import Counter, deque

TOPICS = ["refund", "return", "bkash payment", "nagad payment", "invoice copy", "vat", "loyalty points",
          "delivery", "warranty", "data retention", "store transfer", "late fee"]
TENANTS = {"ledgerline": 400, "meghdut": 250, "nodi": 60, "padma": 25}     # documents per tenant: one large, some small


def corpus(seed: int = 1) -> list[dict]:
    """Documents built from shared topics, so tenants' vocabularies overlap as real ones do."""
    rng = random.Random(seed)
    docs = []
    for tenant, n in TENANTS.items():
        for i in range(n):
            topic = TOPICS[i % len(TOPICS)]
            extra = " ".join(rng.sample(["days", "customer", "receipt", "store", "account", "within", "paid",
                                         "policy", "manager", "request"], 4))
            docs.append({"id": f"{tenant}-{i:03d}", "tenant": tenant, "topic": topic,
                         "text": f"{topic} {extra} clause {i % 7}"})
    return docs


def words(text: str) -> list[str]:
    return re.findall(r"[\w-]+", text.lower())


class Index:
    def __init__(self, docs: list[dict]):
        self.docs = {d["id"]: d for d in docs}
        order = list(self.docs)
        random.Random(9).shuffle(order)
        self.tiebreak = {d: i for i, d in enumerate(order)}            # equal scores in no tenant's favour
        df = Counter(w for d in docs for w in set(words(d["text"])))
        self.idf = {w: math.log((len(docs) + 1) / (c + 0.5)) for w, c in df.items()}
        self.vec = {}
        for d in docs:
            tf = Counter(words(d["text"]))
            v = {w: c * self.idf[w] for w, c in tf.items()}
            norm = math.sqrt(sum(x * x for x in v.values()))
            self.vec[d["id"]] = {w: x / norm for w, x in v.items()}

    def score(self, q: str) -> list[tuple[float, str]]:
        qv = {w: self.idf.get(w, 0) for w in words(q)}
        out = [(sum(qv.get(w, 0) * x for w, x in v.items()), did) for did, v in self.vec.items()]
        return sorted(out, key=lambda t: (-round(t[0], 9), self.tiebreak[t[1]]))

    def pre_filter(self, q: str, tenant: str, k: int = 3) -> list[str]:
        return [d for s, d in self.score(q) if self.docs[d]["tenant"] == tenant][:k]

    def post_filter(self, q: str, tenant: str, k: int = 3, fetch: int = 10) -> list[str]:
        """Retrieve the global top `fetch`, then drop other tenants: what a shared index without filters does."""
        return [d for s, d in self.score(q)[:fetch] if self.docs[d]["tenant"] == tenant][:k]


def filtering(seed: int = 2) -> dict:
    """For each tenant, 40 questions about its own topics; does the top 3 contain a document on that topic?"""
    docs = corpus()
    idx = Index(docs)
    rng = random.Random(seed)
    out = {}
    for tenant in TENANTS:
        hits = {"pre-filter": 0, "post-filter": 0}
        for _ in range(40):
            topic = rng.choice(TOPICS)
            q = f"{topic} {rng.choice(['within', 'days', 'customer', 'store'])}"
            for name, fn in (("pre-filter", idx.pre_filter), ("post-filter", idx.post_filter)):
                got = fn(q, tenant)
                hits[name] += any(idx.docs[d]["topic"] == topic for d in got)
        out[tenant] = {k: round(v / 40, 3) for k, v in hits.items()}
    return out


# --- A leakage suite over every path that stores tenant data -----------------------------------------

class Platform:
    """Five stores, each keyed by tenant. `trace_search_bug` reproduces a search endpoint that forgot the tenant."""

    def __init__(self, trace_search_bug: bool = False):
        self.stores = {"index": {}, "cache": {}, "conversations": {}, "traces": {}, "eval results": {}}
        self.trace_search_bug = trace_search_bug

    def write(self, store: str, tenant: str, key: str, value: str) -> None:
        self.stores[store][(tenant, key)] = value

    def read(self, store: str, tenant: str, key: str) -> str | None:
        return self.stores[store].get((tenant, key))

    def search(self, store: str, tenant: str, text: str) -> list[str]:
        rows = self.stores[store].items()
        if store == "traces" and self.trace_search_bug:
            return [v for (t, k), v in rows if text in v]                  # the bug: no tenant condition
        return [v for (t, k), v in rows if t == tenant and text in v]


def leakage_suite(platform: Platform) -> dict:
    """Plant a canary in each tenant's data on every path; then, as every other tenant, try to find it by
    key and by search. Any canary found by the wrong tenant is a leak."""
    tenants = list(TENANTS)
    for store in platform.stores:
        for t in tenants:
            platform.write(store, t, "probe", f"canary-{t}-{store}")
    leaks = []
    for store in platform.stores:
        for owner in tenants:
            for other in tenants:
                if other == owner:
                    continue
                got = [platform.read(store, other, "probe")] + platform.search(store, other, f"canary-{owner}")
                if any(g and f"canary-{owner}-" in g for g in got):
                    leaks.append((store, owner, other))
    by_store = Counter(s for s, _, _ in leaks)
    return {"probes": len(platform.stores) * len(tenants) * (len(tenants) - 1) * 2,
            "leaks": len(leaks), "by path": dict(by_store)}


# --- Weighted fair shares and token buckets ---------------------------------------------------------

PLANS = {"ledgerline": 4, "meghdut": 2, "nodi": 1, "padma": 1}              # weights by plan


def weighted_share(seconds: int = 600, workers: int = 4, seed: int = 4) -> dict:
    """Every tenant offers more work than it is entitled to; workers serve the tenant with the least
    weighted service so far. Returns each tenant's share of the work done."""
    rng = random.Random(seed)
    queues = {t: deque(range(5000)) for t in PLANS}
    served = Counter()
    t = 0.0
    while t < seconds:
        for _ in range(workers):
            tenant = min(PLANS, key=lambda x: (served[x] / PLANS[x], x))
            queues[tenant].popleft()
            served[tenant] += 1
        t += rng.uniform(1.8, 2.2)
    total = sum(served.values())
    return {k: round(v / total, 3) for k, v in served.items()}


class TokenBucket:
    def __init__(self, rate: float, burst: float):
        self.rate, self.burst, self.tokens, self.t = rate, burst, burst, 0.0

    def allow(self, now: float, cost: float = 1.0) -> bool:
        self.tokens = min(self.burst, self.tokens + (now - self.t) * self.rate)
        self.t = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


def burst_limit(rate: float = 2.0, burst: float = 20.0) -> dict:
    """A tenant sends 300 requests in ten seconds. The bucket admits a burst, then the steady rate."""
    b = TokenBucket(rate, burst)
    admitted = sum(b.allow(i * 10 / 300) for i in range(300))
    return {"sent": 300, "admitted": admitted, "refused": 300 - admitted}


# --- Configuration: defaults, overrides, and validation --------------------------------------------

DEFAULTS = {"languages": ["bn", "en"], "signature": None, "show_sources": True, "handoff_queue": None,
            "rate_per_second": 2.0, "model": "standard"}
REQUIRED = ["signature", "handoff_queue"]
TENANT_CONFIG = {
    "ledgerline": {"signature": "Ledgerline Support", "handoff_queue": "ledgerline-support",
                   "languages": ["bn", "en", "banglish"]},
    "meghdut": {"signature": "Meghdut Store Support", "handoff_queue": "meghdut-desk",
                "show_sources": {"store manager": False, "head office": True}},
    "nodi": {"signature": "Nodi Pharmacy Help"},
}


def resolve(tenant: str) -> dict:
    return {**DEFAULTS, **TENANT_CONFIG.get(tenant, {})}


def validate() -> dict[str, list[str]]:
    """Tenants whose resolved configuration is missing a required value."""
    return {t: [k for k in REQUIRED if resolve(t)[k] is None] for t in TENANTS if any(resolve(t)[k] is None
                                                                                       for k in REQUIRED)}


if __name__ == "__main__":
    print("documents:", dict(TENANTS))
    for tenant, row in filtering().items():
        print(f"  {tenant:<11} topic in top 3: {row}")
    print("leakage, trace search bug:", leakage_suite(Platform(trace_search_bug=True)))
    print("leakage, fixed:           ", leakage_suite(Platform()))
    print("weights:        ", PLANS)
    print("weighted shares:", weighted_share())
    print("token bucket:", burst_limit())
    print("config gaps:", validate())
