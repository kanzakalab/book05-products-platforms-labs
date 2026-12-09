"""What a second customer breaks in a single-tenant PolicyDesk: leakage into context, a noisy neighbour,
a bill nobody can split, and configuration written for one company.

    python3 labs/ch00/second_customer.py
"""

from __future__ import annotations

import heapq
import random
import sys
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.tenancy.corpus import DOCS, QUESTIONS  # noqa: E402
from shared.tenancy.retrieve import TENANT, search  # noqa: E402

CONFIDENTIAL = {d["id"] for d in DOCS if d.get("confidential")}


def leakage(filtered: bool) -> dict:
    """For each tenant's questions: is the right document first, and does the top-3 context hold another
    tenant's document (or a confidential one)?"""
    out = {}
    for tenant, qs in QUESTIONS.items():
        right = leaks = secret = 0
        for q, want in qs:
            ctx = search(q, 3, tenant=tenant if filtered else None)
            right += ctx[:1] == [want]
            foreign = [d for d in ctx if TENANT[d] != tenant]
            leaks += bool(foreign)
            secret += any(d in CONFIDENTIAL for d in foreign)
        out[tenant] = {"questions": len(qs), "right document first": right, "context with another tenant": leaks,
                       "context with a confidential document": secret}
    return out


def queueing(policy: str, workers: int = 4, seed: int = 7) -> dict:
    """Ten minutes of Ledgerline's interactive questions (300) while Meghdut loads 3,000 questions as a batch
    at minute two. Each question takes 2 s of one of four workers. FIFO serves in arrival order; fair takes turns
    between tenants' queues. Returns Ledgerline's waits."""
    rng = random.Random(seed)
    arrivals = [(round(rng.uniform(0, 600), 3), "ledgerline") for _ in range(300)]
    arrivals += [(120.0 + i * 0.01, "meghdut") for i in range(3000)]
    arrivals.sort()
    queues = {"ledgerline": deque(), "meghdut": deque()}
    fifo = deque()
    free = [0.0] * workers                                   # time each worker becomes free
    heapq.heapify(free)
    waits = {"ledgerline": [], "meghdut": []}
    batch_done = 0.0
    i, turn = 0, 0
    while i < len(arrivals) or any(queues.values()) or fifo:
        t = heapq.heappop(free)
        while i < len(arrivals) and arrivals[i][0] <= t:
            (fifo if policy == "fifo" else queues[arrivals[i][1]]).append(arrivals[i])
            i += 1
        pending = fifo if policy == "fifo" else [q for q in queues.values() if q]
        if not pending:                                       # nothing waiting: jump to the next arrival
            heapq.heappush(free, max(t, arrivals[i][0]) if i < len(arrivals) else t)
            if i >= len(arrivals):
                break
            continue
        if policy == "fifo":
            arrived, tenant = fifo.popleft()
        else:
            order = ["ledgerline", "meghdut"]
            q = queues[order[turn % 2]] or queues[order[(turn + 1) % 2]]
            turn += 1
            arrived, tenant = q.popleft()
        start = max(t, arrived)
        waits[tenant].append(start - arrived)
        if tenant == "meghdut":
            batch_done = max(batch_done, start + 2.0)
        heapq.heappush(free, start + 2.0)
    lw = sorted(waits["ledgerline"])
    return {"ledgerline p50 wait": round(lw[len(lw) // 2], 1), "ledgerline p95 wait": round(lw[int(0.95 * (len(lw) - 1))], 1),
            "meghdut batch done at": round(batch_done)}


def bill(seed: int = 3) -> dict:
    """The provider's invoice is one number. Requests tagged with their tenant can be split; untagged cannot."""
    rng = random.Random(seed)
    requests = [(rng.choice(["ledgerline", "meghdut"]), rng.randint(600, 2400), rng.random() < 0.15)
                for _ in range(5000)]                        # tenant, tokens, logged without a tenant tag
    price_per_1k = 12                                        # poisha per 1,000 tokens, a scripted price
    tokens = Counter()
    for tenant, tok, untagged in requests:
        tokens["unknown" if untagged else tenant] += tok
    invoice = sum(tokens.values()) * price_per_1k // 1000
    split = {k: v * price_per_1k // 1000 for k, v in sorted(tokens.items())}
    return {"invoice poisha": invoice, "split": split, "share unattributed": round(tokens["unknown"] / sum(tokens.values()), 3)}


# Questions both tenants' users ask in the same words, and who asks first in the morning.
COMMON = ["how long does a bKash refund take", "refund within how many days", "can I get a refund",
          "how do I get a copy of the receipt", "refund days for bKash"]


def answer(tenant: str, question: str) -> str:
    """What PolicyDesk would answer: the tenant's best document for the question."""
    top = search(question, 1, tenant=tenant)
    return top[0] if top else "no answer"


def shared_cache(keyed_by_tenant: bool) -> dict:
    """An answer cache saves a model call when a question repeats. Ledgerline's staff ask first each morning;
    Meghdut's ask the same words later. Count Meghdut answers served from Ledgerline's cache entries."""
    cache, crossed, hits = {}, [], 0
    for tenant in ("ledgerline", "meghdut"):
        for q in COMMON:
            key = (tenant, q.lower()) if keyed_by_tenant else q.lower()
            if key in cache:
                hits += 1
                owner, doc = cache[key]
                if owner != tenant:
                    crossed.append((q, doc))
            else:
                cache[key] = (tenant, answer(tenant, q))
    return {"cache hits": hits, "answers from another tenant": len(crossed), "examples": crossed[:2]}


ROLES = {"store manager": {"internal": False}, "head office": {"internal": True}}


def role_visibility() -> dict:
    """Within Meghdut: store managers must not receive internal documents; head office may."""
    qs = [q for q, _ in QUESTIONS["meghdut"]]
    out = {}
    for name, rule in (("tenant filter only", None), ("tenant and role filter", "store manager")):
        shown = 0
        for q in qs:
            ctx = search(q, 3, tenant="meghdut")
            if rule and not ROLES[rule]["internal"]:
                ctx = [d for d in search(q, 6, tenant="meghdut") if d not in CONFIDENTIAL][:3]
            shown += any(d in CONFIDENTIAL for d in ctx)
        out[name] = {"store-manager questions": len(qs), "contexts with the internal procedure": shown}
    return out


def unit_economics(price_bdt: int = 15_000, quota: int = 10_000) -> dict:
    """Model cost per question from the month's bill, against a plan's price per question at full use."""
    b = bill()
    per_question = b["invoice poisha"] / 5000
    price_per_question = price_bdt * 100 / quota
    return {"model cost per question (poisha)": round(per_question, 1),
            "plan price per question (poisha)": round(price_per_question, 1),
            "model cost share of price": round(per_question / price_per_question, 3)}


PROMPT = ("You are Ledgerline's support assistant. Answer from Ledgerline policies only. Refunds for annual "
          "plans are allowed within 45 days. Reply in the customer's language. Sign as Ledgerline Support.")


def single_tenant_assumptions(prompt: str = PROMPT) -> list[str]:
    """Phrases in the system prompt that are true for one tenant only."""
    marks = ["Ledgerline", "45 days", "Ledgerline Support"]
    return [m for m in marks if m in prompt]


def show(d: dict, keys: int, indent: str) -> str:
    """A dict printed over two lines, as the chapter shows it."""
    items = [f"{k!r}: {v!r}" for k, v in d.items()]
    return "{" + ", ".join(items[:keys]) + ",\n" + indent + ", ".join(items[keys:]) + "}"


if __name__ == "__main__":
    for name, filtered in (("shared index", False), ("tenant filter", True)):
        print(name)
        for tenant, row in leakage(filtered).items():
            print(f"  {tenant:<11} " + show(row, 3, " " * 15))
    print("fifo:", queueing("fifo"))
    print("fair:", queueing("fair"))
    print("bill: " + show(bill(), 2, " " * 7))
    print("single-tenant phrases in the prompt:", single_tenant_assumptions())
    c = shared_cache(False)
    print("cache, shared:", {k: c[k] for k in ("cache hits", "answers from another tenant")})
    for q, doc in c["examples"]:
        print(f"  Meghdut asked {q!r}, got Ledgerline's {doc}")
    print("cache, per tenant:", shared_cache(True))
    print("unit economics: " + show(unit_economics(), 2, " " * 17))
    for name, row in role_visibility().items():
        print(f"{name}:", row)
