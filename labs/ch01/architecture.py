"""PolicyDesk's components mapped onto a reference architecture for AI products, and the gaps that shows.

    python3 labs/ch01/architecture.py
"""

from __future__ import annotations

LAYERS = ["data and semantics", "retrieval", "model access", "agents", "harness", "experience", "operations"]

# name, layer, path (sync: inside a user's request; async: outside it), state it keeps, tenant-scoped?,
# owner, p95 seconds on the sync path, has a fallback, has tests
COMPONENTS = [
    ("document store", "data and semantics", "async", "policy documents", False, "Tania", 0.0, True, True),
    ("ingestion and chunking", "data and semantics", "async", "chunks", False, "Tania", 0.0, True, True),
    ("glossary", "data and semantics", "async", "terms", False, "Nadia", 0.0, True, False),
    ("search index", "retrieval", "sync", "embeddings and terms", False, "Tania", 0.35, False, True),
    ("context packer", "retrieval", "sync", None, None, "Tania", 0.02, True, True),
    ("provider client", "model access", "sync", None, None, "Kolin", 2.9, False, True),
    ("answer cache", "model access", "sync", "answers", False, "Jasim", 0.01, True, False),
    ("support agent", "agents", "sync", "conversations", False, "support tooling", 0.0, True, True),
    ("finance agent", "agents", "async", "scripts and results", False, "Tania", 0.0, True, True),
    ("harness", "harness", "sync", "checkpoints", False, "Kolin", 0.05, True, True),
    ("assertions and judge", "harness", "sync", None, None, "Kolin", 0.4, True, True),
    ("chat widget", "experience", "sync", "sessions", True, "support tooling", 0.1, True, True),
    ("phone desk tool", "experience", "sync", None, None, None, 0.1, True, False),
    ("traces", "operations", "async", "traces", False, "Jasim", 0.0, True, True),
    ("evaluation gate", "operations", "async", "results", False, "Tania", 0.0, True, True),
    ("audit log", "operations", "async", "records", True, "Rafi", 0.0, True, True),
]
FIELDS = ["name", "layer", "path", "state", "tenant_scoped", "owner", "p95", "fallback", "tested"]
CROSS_CUTTING = ["identity and tenancy", "metering", "policy and security"]
BUDGET_SECONDS = 5.0                    # p95 time to an answer the support floor accepts


def components() -> list[dict]:
    return [dict(zip(FIELDS, c)) for c in COMPONENTS]


def by_layer() -> dict[str, list[str]]:
    return {layer: [c["name"] for c in components() if c["layer"] == layer] for layer in LAYERS}


def gaps() -> dict[str, list[str]]:
    """Each kind of gap the review looks for, with the components that have it."""
    cs = components()
    return {
        "state without a tenant": [c["name"] for c in cs if c["state"] and c["tenant_scoped"] is False],
        "no owner": [c["name"] for c in cs if c["owner"] is None],
        "sync path without a fallback": [c["name"] for c in cs if c["path"] == "sync" and not c["fallback"]],
        "untested": [c["name"] for c in cs if not c["tested"]],
        "cross-cutting concerns with no component": CROSS_CUTTING,      # nothing in the inventory provides them
    }


def latency_budget() -> dict:
    """The sync path's p95s added up, against the budget: an upper bound, since p95s do not simply add."""
    sync = [(c["name"], c["p95"]) for c in components() if c["path"] == "sync" and c["p95"] > 0]
    total = round(sum(p for _, p in sync), 2)
    largest = max(sync, key=lambda t: t[1])
    return {"sync components": len(sync), "sum of p95s": total, "budget": BUDGET_SECONDS,
            "headroom": round(BUDGET_SECONDS - total, 2), "largest": largest,
            "largest share": round(largest[1] / total, 2)}


def tenant_readiness() -> dict:
    """Share of stateful components that keep their state per tenant."""
    stateful = [c for c in components() if c["state"]]
    scoped = [c for c in stateful if c["tenant_scoped"]]
    return {"stateful": len(stateful), "tenant-scoped": len(scoped), "share": round(len(scoped) / len(stateful), 2)}


if __name__ == "__main__":
    for layer, names in by_layer().items():
        print(f"{layer:<19} {', '.join(names)}")
    print()
    for kind, names in gaps().items():
        print(f"{kind:<42} {len(names):>2}  {', '.join(names[:3])}{' ...' if len(names) > 3 else ''}")
    print()
    lb = latency_budget()
    print("latency:", {k: lb[k] for k in ("sync components", "sum of p95s", "budget", "headroom")})
    print("        ", {k: lb[k] for k in ("largest", "largest share")})
    print("tenancy:", tenant_readiness())
